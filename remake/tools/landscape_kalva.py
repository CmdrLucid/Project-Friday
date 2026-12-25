#!/usr/bin/env python3
"""landscape_kalva.py   -- the mainland coast round Kalva, the harbour town of the opening (room 142, godot/intro.gd; user 2026-12-25: 'mach die Landschaft auch fuer das Intro im Hafen .. das ist aber auf dem Festland, nicht auf der Insel der Hauptstadt').
Another country than the island (landscape.py): a wide bay with beaches, a cape with cliffs in the north and one in the south, gentle hills with meadows and fields between hedges, round broad-leaved trees, poplars along the road, blue mountain chains far inland.
The town itself (Out142.glb: quays, cobbles, earth, houses) stays; where its cobbles end this land comes up beside them and lies over their edge in a loose line.  All of it is our own design, nothing is read from the original but the cells of the town (rooms/out142.json).
Writes <assets>/landscape_kalva/: kalva.bin (heights, float16), kalva.png (paint: R way, G sand, B bare rock, A wood floor), kalva.json (place, sea, plants) as godot/landscape.gd wants them, and beside them
kalva_felder.png (colour of the crops, A = how much), kalva_fern.bin (heights + colours of the land beyond, coarse, godot/kalva.gd makes one mesh of it).   SHOW=file.png = a picture from above."""
import json, math, os, random, sys
import numpy as np
from scipy import ndimage as ND
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from landscape import smooth
ASSETS = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")
RES, TILE, SEA, TOP = 4, 256, 2.0, 32.0                       # units per texel, a tile of landscape.gd, the water of the film, the cobbles
X0, Y0, NX, NY = -14 * TILE, -15 * TILE, 24, 22               # the land near the town, tiles
FAR, FR = 12800, 128                                          # the land beyond: half its width, units per point
# the coast, clockwise from the end of the northern quay, in units of the room (x east, y south)
COAST = [(320, -352), (318, -420), (262, -520), (150, -660), (40, -860), (-30, -1120), (-10, -1420), (90, -1760), (280, -2120), (520, -2480), (800, -2700), (1060, -2860), (1320, -2960), (1540, -3010), (1640, -3140), (1500, -3380), (1120, -3640), (900, -4000), (1100, -4900),
         (1900, -5700), (3000, -6300), (3900, -7300), (4100, -8600), (3600, -10500), (4600, -14000), (-14000, -14000), (-14000, 14000), (3600, 14000), (3000, 9500), (2100, 6500), (1500, 4600), (1650, 3700), (1900, 3260), (1820, 3050), (1450, 2900), (980, 2640), (640, 2280), (470, 1900), (450, 1560), (540, 1260), (592, 1080), (592, 992), (592, 272), (496, 272), (496, -352), (400, -352), (400, 160), (320, 160)]
CAPES = [(1420, -3160, 950), (1780, 3180, 800)]               # cliffs here, beaches elsewhere
PEAKS = [(900, -2900, 900, 190), (1250, -3260, 420, 90), (2650, -7500, 1750, 780), (1100, -6400, 1900, 900), (2900, -10200, 2600, 1700), (1500, 3150, 800, 160), (-2300, -700, 1500, 150)]      # single hills: x, y, radius, height.  The first five are what one sees from the terrace over the bay
ROAD = [(-300, 680), (-420, 678), (-620, 640), (-880, 700), (-1130, 830), (-1420, 800), (-1690, 620), (-1960, 540), (-2300, 640), (-2700, 560), (-3100, 330), (-3700, 260), (-4600, 420)]
LANE = [(-880, 700), (-930, 430), (-820, 160), (-640, -120), (-560, -430), (-640, -760), (-760, -1080), (-700, -1480), (-520, -1900), (-340, -2400), (-250, -2900), (-420, -3500), (-380, -4200)]      # along the bay to the north
FARMS = [(-560, -30, 200), (-1230, 560, 95), (-860, -1010, 60), (-1900, 330, 150), (-330, -2250, 40)]      # x, y, turn
def noise(X, Y, size, seed, octaves=1, gain=.5, ridged=False):
    """soft random field, about -1 .. 1, the same at a place whatever the grid (the near and the far map must meet)"""
    out = 0.0; amp = 1.0; tot = 0.0
    for o in range(octaves):
        s = size / 2 ** o; n = int(2 * 15000 / s) + 6; g = np.random.default_rng(seed * 100 + o).uniform(-1, 1, (n, n)).astype(np.float32)
        f = ND.map_coordinates(g, [(Y + 15000) / s + 2, (X + 15000) / s + 2], order=3, mode="nearest", output=np.float32); f = np.clip(f * 1.5, -1, 1); out = out + amp * ((1 - np.abs(f)) ** 2 if ridged else f); tot += amp; amp *= gain
    return out / tot
def curve(P, n=14):
    """the points as a soft line (Catmull-Rom)"""
    P = [P[0]] + P + [P[-1]]; o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)))
    return o + [P[-1]]
class Coast:
    """distance to the coast (inland +, out at sea -), reckoned once on 16 units for all of it"""
    def __init__(s):
        s.r = 16; s.o = 14000; n = 2 * s.o // s.r; im = Image.new("L", (n, n)); P = [c for c in COAST]
        ImageDraw.Draw(im).polygon([((x + s.o) / s.r, (y + s.o) / s.r) for x, y in P], fill=1); m = np.asarray(im) > 0; yy, xx = np.meshgrid(np.arange(n), np.arange(n), indexing="ij"); X, Y = xx * s.r - s.o, yy * s.r - s.o
        w = smooth(150, 1100, np.maximum(np.maximum(-384 - X, X - 640), np.maximum(-352 - Y, Y - 992)))      # at the town it stays where the quays end
        wx, wy = noise(X, Y, 760, 71, 4) * 150 * w, noise(X, Y, 760, 72, 4) * 150 * w; m = ND.map_coordinates(m.astype(np.float32), [yy + wy / s.r, xx + wx / s.r], order=1, mode="nearest") > .5
        s.d = ND.gaussian_filter((ND.distance_transform_edt(m) - ND.distance_transform_edt(~m)).astype(np.float32) * s.r, 1.2)
    def __call__(s, X, Y): return ND.map_coordinates(s.d, [(Y + s.o) / s.r, (X + s.o) / s.r], order=1, mode="nearest")
def ground(X, Y, coast, st):
    """height of the open country; st = distance to the cobbles of the town"""
    d = coast(X, Y); n1, n2, n3 = noise(X, Y, 1500, 1, 3), noise(X, Y, 520, 2, 3), noise(X, Y, 130, 3, 3)
    cliff = np.zeros_like(d)
    for x, y, r in CAPES: cliff = np.maximum(cliff, smooth(r, r * .45, np.hypot(X - x, Y - y)))
    cliff = np.maximum(cliff, smooth(.42, .70, noise(X, Y, 900, 9, 2)) * smooth(2600, 4200, st))
    far = np.minimum(np.maximum(d, 0), st * 1.15)
    roll = 290 * smooth(650, 3000, far) * (.52 + .48 * n1) + 84 * smooth(260, 1300, far) * (n2 + .25) + 5 * n3 * smooth(40, 300, far) + 15 * smooth(30, 420, st) * smooth(60, 300, d)
    for x, y, r, t in PEAKS: roll = roll + t * smooth(r, 0, np.hypot(X - x, Y - y) * (1 + .22 * n2)) * smooth(0, 200, d) * (1 + .25 * noise(X, Y, 700, 8, 3))
    roll = np.maximum(roll, -6 + 3 * n3)
    foot = 420 * smooth(2600, 5600, far) * noise(X, Y, 2300, 5, 4, .5, True); mount = 1750 * smooth(5000, 8600, far) * (.25 + noise(X, Y, 3600, 6, 6, .52, True)) ** 1.25
    plain = TOP + 1.2 + roll + foot + mount
    low = SEA + (plain - SEA) * smooth(-20, 300 + 60 * n2, d) ** .9                    # it runs out flat: beach
    high = SEA + (plain + (62 + 26 * n2) * smooth(420, 60, d) - SEA) * (.52 * smooth(0, 16 + 8 * n3, d + 14 * n3) + .48 * smooth(26, 46, d + 26 * n3))      # cliff with a ledge
    land = low * (1 - cliff) + high * cliff; bed = SEA - 1 - (30 - 14 * cliff) * smooth(0, 260 * (1 - cliff) + 40, -d) - 12 * smooth(200, 500, -d)
    return np.where(d > 0, land, np.minimum(bed, SEA - .5)), d, cliff
def line_dist(P, X, Y, reach):
    """distance of every point to a line, up to reach"""
    out = np.full(X.shape, float(reach)); C = curve(P)
    for (ax, ay), (bx, by) in zip(C, C[1:]):
        i0, i1 = [int((v - Y0) / RES) for v in (min(ay, by) - reach, max(ay, by) + reach)]; j0, j1 = [int((v - X0) / RES) for v in (min(ax, bx) - reach, max(ax, bx) + reach)]; w = (slice(max(0, i0), max(0, i1)), slice(max(0, j0), max(0, j1)))
        if not out[w].size: continue
        vx, vy = bx - ax, by - ay; t = np.clip(((X[w] - ax) * vx + (Y[w] - ay) * vy) / max(1e-6, vx * vx + vy * vy), 0, 1); out[w] = np.minimum(out[w], np.hypot(X[w] - ax - t * vx, Y[w] - ay - t * vy))
    return out
# crops: colour (as town_grass is painted, sRGB 0..1), how much of it, how often
CROPS = [("wiese", (0, 0, 0), 0, 5), ("weizen", (.86, .68, .26), .88, 4), ("gerste", (.74, .72, .36), .74, 2), ("jung", (.47, .72, .30), .62, 3), ("raps", (.93, .80, .20), .72, 1), ("lavendel", (.52, .42, .76), .70, 1), ("acker", (.60, .40, .24), .80, 1)]
def main():
    S = (NY * TILE // RES, NX * TILE // RES); yy, xx = np.meshgrid(np.arange(S[0]), np.arange(S[1]), indexing="ij"); X, Y = X0 + (xx + .5) * RES, Y0 + (yy + .5) * RES      # a texel is read at its middle
    D = json.load(open(os.path.join(ASSETS, "rooms", "out142.json"))); town = np.zeros(S, bool); water = np.zeros(S, bool)
    for x, y, k, _ in D["ground"]:
        w = (slice((16 * y - Y0) // RES, (16 * y + 16 - Y0) // RES), slice((16 * x - X0) // RES, (16 * x + 16 - X0) // RES))
        if k in "kd": town[w] = True
        elif k == "w": water[w] = True
    house = np.zeros(S, bool)                                 # houses on the lawn: level ground round them
    for a, b, c, d in ((-32, 64, 16, 288), (112, 96, 304, 240)): house[(b - Y0) // RES:(d - Y0) // RES, (a - X0) // RES:(c - X0) // RES] = True
    st = ND.distance_transform_edt(~(town | house)) * RES; inside = ND.distance_transform_edt(town) * RES; coast = Coast(); print("kalva: %d x %d texels" % (S[1], S[0]), flush=True)
    h, d, cliff = ground(X, Y, coast, st)
    road = np.minimum(line_dist(ROAD, X, Y, 90), line_dist(LANE, X, Y, 90) + 4); soft = ND.gaussian_filter(h, 9); h = np.where(d > 60, h + (soft - 1.5 - h) * smooth(60, 14, road), h)
    farm = np.full(S, 999.0)
    for x, y, _ in FARMS: r = np.hypot(X - x, Y - y); farm = np.minimum(farm, r); m = r < 60; h += (h[m].mean() - h) * smooth(170, 60, r)
    # ---- beside the town: the lawn lies over the edge of the cobbles in a loose line, below the cobbles it goes down out of sight
    rag = noise(X, Y, 60, 21, 3) * 7 + noise(X, Y, 18, 22) * 2; t = np.where(town, -inside, st) + rag * smooth(60, 10, st) - 1; near = TOP + np.where(t > 0, np.minimum(t * .14, 1.5), np.maximum(t * .5, -14)); shore = SEA + (near - SEA) * smooth(-6, 60, d); h = np.where(town, near, np.where(d > -6, shore + (h - shore) * smooth(16, 150, st), h))
    wd = ND.distance_transform_edt(~water) * RES; quay = np.where(town, smooth(30, 14, wd), 0)
    strip = town & (X > 304) & (X < 320) & (Y < 160); h = np.where(town, h - 44 * np.maximum(quay, strip * smooth(306, 313, X)), h); off = ND.distance_transform_edt(~town) * RES; h = np.where(~town & (water | (d <= 0)), np.minimum(h, SEA - 2) - (36 + np.minimum(h, SEA - 2)).clip(0) * np.where(off < 30, 1, smooth(230, 60, off)), h)      # deep before the quays, from there it rises slowly to the beaches
    # ---- the quays end in the open: heaps of blocks round their heads, as breakwaters have them
    heap = np.full(S, -99.0)
    for ax, ay, bx, by, r, top in ((408, -372, 492, -372, 42, 30), (322, -366, 300, -440, 34, 27), (588, 1010, 596, 1070, 38, 27)):
        vx, vy = bx - ax, by - ay; u = np.clip(((X - ax) * vx + (Y - ay) * vy) / (vx * vx + vy * vy), 0, 1); r_ = np.hypot(X - ax - u * vx, Y - ay - u * vy) + 13 * noise(X, Y, 34, 25, 2); heap = np.maximum(heap, -34 + (top + 34) * smooth(r + 16, r * .45, r_))
    heap += 9 * noise(X, Y, 24, 26, 2) * (heap > -20); piled = (heap > h) & ~town & (heap > -20); h = np.where(~town, np.maximum(h, np.where(heap > -30, heap, -99)), h)
    # ---- rock is not smooth, and lies in layers
    gy, gx = np.gradient(h, RES); slope = np.hypot(gx, gy); steep = smooth(.6, 1.6, ND.gaussian_filter(slope, 1.6)) * (st > 40) * cliff; h += (noise(X, Y, 40, 31, 3) * 8 + noise(X, Y, 110, 32, 3, .5, True) * 13 - 5) * steep
    lay = 15.0; w = 9 * noise(X, Y, 190, 33, 2); q = (h + w) / lay; f = q - np.floor(q); h = np.where(h > SEA + 4, h + (lay * (np.floor(q) + smooth(.3, .8, f)) - w - h) * .7 * steep, h); gy, gx = np.gradient(h, RES); slope = np.hypot(gx, gy)
    # ---- fields: a net of strips, bent, turned from region to region; between two of them a green seam with hedges and trees
    a = .42 + .5 * noise(X, Y, 3000, 41); bx, by = X + 130 * noise(X, Y, 700, 42, 2), Y + 130 * noise(X, Y, 700, 43, 2); u, v = bx * math.cos(.45) + by * math.sin(.45), -bx * math.sin(.45) + by * math.cos(.45)
    row = np.floor(v / 300); fv = v / 300 - row; wide = 340 + 210 * ((row * 7.31) % 1); uu = u / wide + (row * .618) % 1; col = np.floor(uu); fu = uu - col; seam = np.minimum(np.minimum(fv, 1 - fv) * 300, np.minimum(fu, 1 - fu) * wide)      # units to the border of the strip
    key = ((row * 73856093).astype(np.int64) ^ (col * 19349663).astype(np.int64)) & 0xffff; bag = [i for i, c in enumerate(CROPS) for _ in range(c[3])]; pick = np.array([bag[random.Random(int(k) * 7 + 3).randrange(len(bag))] for k in range(0x10000)])[key]
    tame = smooth(70, 130, st) * smooth(190, 300, d) * smooth(.30, .18, ND.gaussian_filter(slope, 3)) * smooth(-.35, -.10, noise(X, Y, 1100, 45, 2) + .35 * smooth(1800, 500, st)) * smooth(18, 26, road) * smooth(70, 100, farm)
    hard = smooth(48, 56, st) * smooth(215, 235, d) * smooth(22, 25, road) * smooth(74, 80, farm); num = (row - row.min()).astype(np.int64) * 4096 + (col - col.min()).astype(np.int64); cnt = np.bincount(num.ravel()); mean = np.bincount(num.ravel(), tame.ravel()) / np.maximum(1, cnt); tame = (mean[num] > .52) * hard      # a field is there as a whole or not at all
    wob = 5 * noise(X, Y, 44, 46, 2); full = smooth(9, 14, seam + wob) * tame; crop = np.zeros(S + (4,))
    for i, (_, c, k, _) in enumerate(CROPS):
        m = pick == i; crop[m, :3] = c; crop[..., 3] = np.where(m, k * full, crop[..., 3])
    plough = np.where(pick == len(CROPS) - 1, full, 0); crop[pick == len(CROPS) - 1, 3] = 0      # bare earth is painted as the ways are: no grass on it
    tone = 1 + .10 * noise(X, Y, 240, 47, 3); crop[..., :3] *= tone[..., None]
    # ---- paint
    way = smooth(17, 11, road + 3 * noise(X, Y, 40, 51, 2)) * (st > 0); yard = smooth(62, 44, farm + 8 * noise(X, Y, 60, 52, 2)); way = np.maximum(np.maximum(way, .9 * yard), .85 * plough)
    sand = (d < 400) * smooth(SEA + 20, SEA + 11, h + 5 * noise(X, Y, 90, 53, 3)) * smooth(.62, .34, slope) * smooth(20, 60, st); sand = np.where(water, 1, sand)
    wood = smooth(.22, .50, noise(X, Y, 900, 54, 3) + .30 * smooth(180, 420, h) - .9 * full) * smooth(420, 800, st) * smooth(.7, .4, slope) * smooth(200, 330, d) * smooth(30, 60, road) * smooth(120, 200, farm)
    bare = np.maximum(piled * 1.0, smooth(700, 900, h)); way = way * ~piled; paint = np.dstack([way, sand * ~piled, bare, wood])
    # ---- plants
    rnd = random.Random(142); plants = {"pine": [], "shrub": [], "bush": [], "rock": [], "leaf": [], "poplar": []}; taken = {}
    at = lambda x, y: (min(S[0] - 1, max(0, int((y - Y0) / RES))), min(S[1] - 1, max(0, int((x - X0) / RES))))
    def put(k, x, y, size, apart):
        i = at(x, y)
        if town[i] or water[i] or house[i] or plough[i] > .5 or h[i] < SEA + 14 or slope[i] > .5 and k != "rock" or st[i] < (34 if k in ("leaf", "poplar") else 14) or (way[i] > .3 or cliff[i] > .2 and d[i] < 110) and k != "rock": return False
        g = (int(x // 64), int(y // 64))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for q in taken.get((g[0] + a, g[1] + b), ()):
                    if (q[0] - x) ** 2 + (q[1] - y) ** 2 < (apart + q[2]) ** 2 / 4: return False
        taken.setdefault(g, []).append((x, y, apart)); z = float(h[max(0, i[0] - 1):i[0] + 2, max(0, i[1] - 1):i[1] + 2].min()); plants[k].append([round(x, 1), round(y, 1), round(z - (.8 if k != "rock" else 3), 1), rnd.randrange(360), round(size, 2)]); return True
    for P, gap in ((ROAD, 74), (LANE, 118)):                  # poplars along the road, now and then one is missing
        C = curve(P, 40); run = 0
        for (ax, ay), (bx, by) in zip(C, C[1:]):
            l = math.hypot(bx - ax, by - ay); run += l
            if run < gap or not l: continue
            run = 0
            for s in (-1, 1):
                if rnd.random() < .80: put("poplar" if P is ROAD or rnd.random() < .25 else "leaf", bx - (by - ay) / l * 31 * s + rnd.uniform(-4, 4), by + (bx - ax) / l * 31 * s + rnd.uniform(-4, 4), rnd.uniform(.85, 1.2), 30)
    for x, y, a in FARMS:                                      # a few fruit trees round every farm
        for k in range(26): r, b = rnd.uniform(75, 165), rnd.uniform(0, 6.283); put("leaf", x + r * math.cos(b), y + r * math.sin(b), rnd.uniform(.6, .95), 34)
    n = S[0] * S[1]; order = np.random.default_rng(9).permutation(n)[:150000]
    for i in order:
        y, x = divmod(int(i), S[1]); i = (y, x); px, py = X[i] + rnd.uniform(-2, 2), Y[i] + rnd.uniform(-2, 2); r = rnd.random()
        if wood[i] > .35:
            if r < .20: put("pine" if rnd.random() < .10 else "leaf", px, py, rnd.uniform(.9, 1.45), 44)
        elif tame[i] > .4 and seam[i] < 13:                    # hedges between the fields
            if r < .52: put("bush", px, py, rnd.uniform(.8, 1.35), 15)
            elif r < .72: put("leaf", px, py, rnd.uniform(.8, 1.35), 62)
        elif full[i] > .5 and pick[i] == 0 and key[i] % 3 == 0:      # an orchard
            if r < .30: put("leaf", px, py, rnd.uniform(.55, .75), 46)
        elif full[i] < .1 and r < .030: put("leaf" if rnd.random() < .62 else "bush", px, py, rnd.uniform(.75, 1.5), 60)
        elif cliff[i] > .3 and slope[i] > .5 and r < .02: put("rock", px, py, rnd.uniform(.6, 1.8), 40)
    n = 0
    for _ in range(6000):                                      # loose blocks on the heaps and a few along the beach
        x, y = (rnd.uniform(250, 520), rnd.uniform(-470, -345)) if _ % 2 else (rnd.uniform(560, 640), rnd.uniform(990, 1110)); i = at(x, y)
        if piled[i] and h[i] > -8 and not any((q[0] - x) ** 2 + (q[1] - y) ** 2 < 150 for q in plants["rock"][-90:]) and n < 70: n += 1; plants["rock"].append([round(x, 1), round(y, 1), round(float(h[i]) - 5, 1), rnd.randrange(360), round(rnd.uniform(.55, 1.25), 2)])
    farms = [[x, y, round(float(h[at(x, y)]), 1), a] for x, y, a in FARMS]
    # ---- the land beyond: coarse, with its colours, a little lower where the two overlap
    n = 2 * FAR // FR + 1; ax = np.arange(n) * FR - FAR; FX, FY = np.meshgrid(ax, ax); fst = np.hypot(np.maximum(np.maximum(-384 - FX, FX - 592), 0), np.maximum(np.maximum(-352 - FY, FY - 992), 0)); fh, fd, fc = ground(FX.astype(float), FY.astype(float), coast, fst); gy, gx = np.gradient(fh, FR); sl = np.hypot(gx, gy)
    c = np.array([.36, .56, .24]) * (1 + .16 * noise(FX, FY, 700, 61, 3))[..., None]; k = smooth(0, .3, noise(FX, FY, 420, 62, 2)) * smooth(900, 500, fh); c = c * (1 - .55 * k[..., None]) + np.array([.74, .66, .32]) * .55 * k[..., None]
    k = smooth(.05, .35, noise(FX, FY, 900, 54, 3) + .25 * smooth(180, 420, fh)) * smooth(1250, 850, fh); c = c * (1 - .8 * k[..., None]) + np.array([.18, .38, .20]) * .8 * k[..., None]; k = np.maximum(smooth(.45, .75, sl), smooth(1050, 1500, fh)); c = c * (1 - k[..., None]) + np.array([.43, .50, .54]) * k[..., None]
    k = smooth(SEA + 22, SEA + 10, fh); c = c * (1 - k[..., None]) + np.array([.88, .80, .60]) * k[..., None]
    o = os.path.join(ASSETS, "landscape_kalva"); os.makedirs(o, exist_ok=True); h.astype("<f2").tofile(os.path.join(o, "kalva.bin")); Image.fromarray((np.clip(paint, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(o, "kalva.png")); Image.fromarray((np.clip(crop, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(o, "kalva_felder.png"))
    np.dstack([fh, c]).astype("<f4").tofile(os.path.join(o, "kalva_fern.bin"))
    json.dump(dict(res=RES, x=X0, y=Y0, w=S[1], h=S[0], sea=SEA, rooms={"142": [0, 0, 0]}, farms=farms, far=[n, FR, -FAR], plants=plants), open(os.path.join(o, "kalva.json"), "w")); print("kalva: heights %.0f .. %.0f, beyond up to %.0f, %s" % (h.min(), h.max(), fh.max(), {k: len(v) for k, v in plants.items()}))
    if os.environ.get("SHOW"):
        li = np.clip(.8 + (-gx_(h)[0] * .5 - gx_(h)[1] * .5), .3, 1.3)[..., None]; col = np.where((h < SEA)[..., None], np.array([40, 100, 170.]), np.array([96, 160, 66.])); k = crop[..., 3:]; col = col * (1 - k) + crop[..., :3] * 255 * k; k = paint[..., 3:]; col = col * (1 - .5 * k)
        k = paint[..., 1:2] * (h > SEA)[..., None]; col = col * (1 - k) + np.array([232, 210, 150]) * k; k = paint[..., :1]; col = col * (1 - k) + np.array([204, 150, 88]) * k; col[(slope > .7) & (h > SEA)] = (170, 140, 90); col[town] = (120, 120, 130); im = Image.fromarray(np.clip(col * li, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
        for k, c, r in (("bush", (60, 130, 50), 2), ("leaf", (30, 90, 40), 5), ("poplar", (10, 70, 60), 3), ("pine", (10, 50, 40), 3), ("rock", (90, 80, 70), 2)):
            for q in plants[k]: a, b = (q[0] - X0) / RES, (q[1] - Y0) / RES; dr.ellipse((a - r, b - r, a + r, b + r), fill=c)
        im.save(os.environ["SHOW"])
def gx_(h): a, b = np.gradient(h, RES); return b, a
if __name__ == "__main__": main()
