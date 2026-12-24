"""wet_rooms.py - what tools/outdoor_room.py cannot read from the map alone in the rooms before the two shrines (2026-12-23): swamp 431 436 432 433 and the waterfall 426.
first(n, C)  throws away the spare picture pieces beside the map;  ground(n, C, G, P) sorts the cells;  things(n, G, items, x0, x1, y0, y1) adds what stands there and the ring;  EXITS = passages set by hand.
Cells = height map cells, items = [file, x, y, z, yaw, scale] in units.  In the swamp every cell is water (kind w, height 0): the boardwalk is a thing 16 above it (Nigel walks on the original heights), reeds are things on the closed cells."""
import math, os, random
CLIP = {433: (1, 0, 31, 26), 426: (15, 13, 39, 44)}
WALK = {432: (8, 144, [(-144, 96), (128, 656)]), 436: (8, 144, [(-144, 96), (128, 656)]), 431: (10, 176, [(-144, 176)]), 433: (13, 224, [(416, 656)])}      # room: first row, middle in units, from .. to
HOLE = {432: 304, 436: 304}                    # half of the boardwalk is broken here
LAND = {431: lambda x, y: x >= 11, 433: lambda x, y: x <= 24 and not (y >= 21 and x >= 16) and not (y >= 24 and x >= 15)}      # the rest is swamp
EXITS = {433: {5: dict(at=[70, 232], dir=[1, 0], zone=[0, 208, 48, 48], z=16), 11: dict(at=[168, 132], dir=[0, 1], zone=[144, 84, 48, 32], z=16), 432: dict(at=[488, 224], dir=[-1, 0], zone=[500, 200, 60, 48], z=16)}, 432: {433: dict(at=[30, 144], dir=[1, 0], zone=[-46, 120, 60, 48], z=16), 436: dict(at=[482, 144], dir=[-1, 0], zone=[498, 120, 60, 48], z=16)},
    436: {432: dict(at=[30, 144], dir=[1, 0], zone=[-46, 120, 60, 48], z=16), 431: dict(at=[482, 144], dir=[-1, 0], zone=[498, 120, 60, 48], z=16)}, 431: {436: dict(at=[30, 176], dir=[1, 0], zone=[-46, 152, 60, 48], z=16)},
    426: {177: dict(at=[566, 544], dir=[1, 0], zone=[520, 524, 30, 40], z=0), 425: dict(at=[582, 224], dir=[-1, 0], zone=[594, 196, 60, 56], z=0)}}
# trees measured on the drawings (data/proxies/twig_*.obj): foot x, y, height
TREES = {431: [(95, 73, 19), (53, 139, 11), (61, 283, 40)], 432: [(43, 41, 27), (63, 25, 24), (464, 36, 22), (271, 253, 9), (472, 54, 17), (477, 251, 40), (101, 245, 41), (300, 34, 27), (310, 20, 17), (265, 255, 40), (464, 56, 41)],
    433: [(424, 60, 46), (384, 424, 19), (421, 427, 36), (423, 423, 11), (401, 65, 19), (436, 68, 41), (451, 43, 19), (458, 64, 17)]}; TREES[436] = TREES[432]
S = "swamp_things/%s.glb"

def first(n, C):
    if n in CLIP: a, b, c, d = CLIP[n]; [C.pop(k) for k in list(C) if not (a <= k[0] <= c and b <= k[1] <= d)]
def swamp(n, k): return n in WALK and not LAND.get(n, lambda x, y: False)(*k)
def ground(n, C, G, P):
    reeds = []
    if n in WALK:
        y0 = WALK[n][0]
        for k in [k for k in set(C) | set(G) if swamp(n, k)]:
            h = C[k]["h"] if k in C else 0
            if h >= 1 and k[1] not in (y0, y0 + 1): reeds.append((k, h))
            G[k] = ["w", 0]; P.pop(k, None)
    if n == 433:
        for k in ((7, 10), (16, 10), (21, 10), (7, 18), (16, 18), (21, 18)): G[k] = ["g", 1]
        for k in ((9, 6), (10, 6), (11, 6)): G[k] = ["r", 9]
    if n == 426:
        for y in range(13, 45):
            for x in range(15, 40):
                k = (x, y)
                if k not in C and (28 <= x <= 34 and 15 <= y <= 39 or 21 <= x <= 34 and 34 <= y <= 39): G[k] = ["r", 4]; P.pop(k, None)
        for k in [(x, y) for x in range(21, 26) for y in range(34, 39)]: G[k] = ["r", 4]; P.pop(k, None)
        for k in [(33, y) for y in range(30, 38)]: G[k] = ["r", 4]; P.pop(k, None)
        for k in [(34, y) for y in range(29, 39) if y not in (37, 38)]: G[k] = ["g", 0]; P.pop(k, None)
        for y in range(22, 27):
            for x in (15, 16): G[(x, y)] = ["w", 0] if x == 15 and 23 <= y <= 25 else ["g", 0]; P.pop((x, y), None)
    return reeds
def ring(n, x, y, box):
    """kind and height of a cell outside the map, None = as everywhere (like the nearest cell)"""
    x0, x1, y0, y1 = box
    if n == 426: return ["r", 20] if x < 15 else ["r", 9] if y < 12 and x < 34 else ["r", 12] if y < 10 else None
    if n == 433: return ["w", 0] if x >= 25 and y >= 0 and not (y < 1) or x >= 16 and y > 24 else ["r", 9] if y < 1 or x < 1 else None
    if n in (432, 436) or n == 431 and x < 11: return ["w", 0]
def things(n, G, items, reeds, box):
    rnd = random.Random(n * 7); x0, x1, y0, y1 = box; put = lambda f, x, y, z=0, w=0, s=1: items.append([f, x, y, z, w, s])
    if n in WALK:
        r0, my, parts = WALK[n]; stock = (96, 48, 32, 16)
        for a, b in parts:
            x = a
            while b - x > 8:
                L = next(q for q in stock if q <= b - x + .1); hole = HOLE.get(n) and x <= HOLE[n] - 40 and x + L >= HOLE[n] + 40 and L == 96; put(S % ("Boardwalk_%s" % ("Hole_96" if hole else L)), x + L / 2, my, 16, 0 if not hole and rnd.random() < .5 else 0); x += L
        have = set()
        for (x, y), h in reeds: have.add((x, y)); put(S % "Swamp_Reeds_16", 16 * x + 8 + rnd.uniform(-1.5, 1.5), 16 * y + 8 + rnd.uniform(-1.5, 1.5), 0, rnd.randrange(360), round(rnd.uniform(.95, 1.12) * (1.22 if h > 1 else 1), 2))
        seeds = [(rnd.randint(x0 - 9, x1 + 9), rnd.randint(y0 - 9, y1 + 9), rnd.uniform(1.6, 3.6)) for _ in range(34)]      # islands of reeds round the room are ours
        for x in range(x0 - 9, x1 + 10):
            for y in range(y0 - 9, y1 + 10):
                if x0 <= x <= x1 and y0 <= y <= y1 or G.get((x, y), "?")[0] != "w" or abs(16 * y + 8 - my) < 34 or not any(math.hypot(x - a, (y - b) * 1.3) < r for a, b, r in seeds): continue
                put(S % "Swamp_Reeds_16", 16 * x + 8 + rnd.uniform(-2, 2), 16 * y + 8 + rnd.uniform(-2, 2), 0, rnd.randrange(360), round(rnd.uniform(.95, 1.3), 2))
        for a, b, r in seeds:
            if rnd.random() < .55 and not (x0 <= a <= x1 and y0 <= b <= y1) and G.get((a, b), "?")[0] == "w" and abs(16 * b - my) > 40: put(S % ("Dead_Tree_%d" % rnd.randint(1, 3)), 16 * a + 8, 16 * b + 8, 0, rnd.randrange(360), round(rnd.uniform(.9, 1.3), 2))
        for x, y, h in TREES[n]: k = 1 if h > 33 else 2 if h > 21 else 3 if h > 13 else 0; put(S % ("Dead_Tree_%d" % k if k else "Dead_Stumps"), x, y, 0, rnd.randrange(360), round(h / {1: 40, 2: 26, 3: 18, 0: 11}[k], 2))
    if n == 433:
        put(S % "Rock_Face", 168, 112, 16); put(S % "Gate_Recess", 94, 101, 16); put(S % "Gate_Recess", 242, 101, 16);      # rock behind both edges of the face
        put(S % "Gate_Recess", 30, 232, 16, 90)      # the gate itself: godot/route.gd
        for x, y in ((7, 10), (16, 10), (21, 10), (7, 18), (16, 18), (21, 18)): put("outdoor_things/Stone_Face.glb", 16 * x + 8, 16 * y + 8, 17, 90)
    if n == 426:
        put(S % "Cave_Arch", 541, 544, 0, 90); put(S % "Paving", 566, 544, 1.6, 90)
        for y in (31, 36): put("outdoor_things/Shrine_Pillar.glb", 34 * 16 + 8, 16 * y + 8, .6, 0)
        for x, y, w, s in ((264, 372, 90, .8), (264, 412, 90, .8), (252, 354, 0, .55), (252, 432, 0, .55)): put(S % "Fence_Rustic", x, y, 0, w, s)
        put("cave_kit/Cave_Fall_High.glb", 246, 400, -18, 90)
        for y, z, k in ((505, 236, 1), (310, 150, 1), (630, 118, 1.05)): put(S % "Rock_Shelf", 240, y, z, 90, k); put("massan_square/Pine.glb", 249, y - 5, z + 1, 40, .9); put("massan_square/Pine.glb", 247, y + 7, z + 1, 200, .62)
SKIP = {148: [(17, y, 18, y) for y in range(19, 25)] + [(16, 21, 17, 21), (16, 22, 17, 22), (17, 20, 17, 21), (17, 23, 17, 22)], 433: [(x, 6, x, 7) for x in range(7, 14)] + [(1, y, 2, y) for y in range(12, 17)], 426: [(33, y, 34, y) for y in range(31, 37)]}      # no rock wall between these two cells: a piece of its own stands there
