#!/usr/bin/env python3
"""landscape.py NAME ROOM ROOM ..   -- a real landscape round the outdoor rooms instead of blocks of cells (user 2026-12-25: 'wirklich schoene Landschaften .. nicht mehr dieses eckige Raumdesign'; 'soll noch fluessig am Deck laufen').
Where Nigel walks the ground keeps the height of every cell (remake/rooms), only the steps become rounded banks and the ways get soft edges.  Round that everything is ours: steep rises and coasts right beside the way (they shut it),
hills, mountains inland, bays, beaches and needles of rock in the sea.  Writes, into <assets>/landscape/: NAME.bin = heights (float16) + NAME.png = paint (R way, G sand, B bare rock, A wood floor), both one texel per RES units, and
NAME.json = place, size, rooms, sea, plants.  godot/landscape.gd lets the graphics chip shape a flat grid with them.  Needs numpy, scipy, pillow (made here once, the players get the files)."""
import json, math, os, random, sys
import numpy as np
from scipy import ndimage as ND
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import world as WO
ASSETS = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")
RES = 4; K = 16 // RES; EDGE = 72                      # units per texel; texels per cell; cells of our own land round the rooms
SEA_AT = {"ryuma": (183, 1.2)}                        # the water of a landscape: its height in one of the rooms (183: the rafts float on it); one level for all of them
# per room: what lies beside it where the rooms of the original just end
SIDES = {438: "WEN", 439: "WN", 610: "", 183: ""}      # letters = land rises on these sides, the others fall to the sea; "" = as its ring says
def fbm(shape, size, seed, octaves=5, gain=.5, ridged=False):
    """soft random field about -1 .. 1 (ridged: 0 .. 1 with sharp crests); size = texels of the largest swell"""
    r = np.random.default_rng(seed); out = np.zeros(shape); amp = 1.0; tot = 0
    for o in range(octaves):
        s = max(2.0, size / 2 ** o); n = (int(shape[0] / s) + 4, int(shape[1] / s) + 4); g = r.uniform(-1, 1, n); yy = np.arange(shape[0]) / s + 1; xx = np.arange(shape[1]) / s + 1
        f = ND.zoom(g, 1, order=1) if False else ND.map_coordinates(g, np.meshgrid(yy, xx, indexing="ij"), order=3, mode="nearest"); f = np.clip(f * 1.5, -1, 1)
        out += amp * ((1 - np.abs(f)) ** 2 if ridged else f); tot += amp; amp *= gain
    return out / tot
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def main(name, R):
    SEA = json.load(open(WO.FILE))[str(SEA_AT[name][0])][2] + SEA_AT[name][1]
    P = {int(k): v for k, v in json.load(open(WO.FILE)).items()}; D = {n: WO.load(n) for n in R}; C = {n: WO.cells(n) for n in R}; T = {n: (P[n][0] // 16, P[n][1] // 16, P[n][2]) for n in R}; core = {}; ringw = {}; ringl = {}
    for n in R:
        g = {(x, y): (k, h) for x, y, k, h in D[n]["ground"]}; way = {(q[0], q[1]): q[2] for q in D[n].get("way", [])}
        for (x, y), (k, h) in g.items():
            q = (x + T[n][0], y + T[n][1])
            if (x, y) in C[n]: b = bool(C[n][(x, y)][1]); core[q] = (16.0 * (h if b else C[n][(x, y)][0]) + T[n][2], k if k != "r" else "g", b, n) if k != "w" else (SEA - 26, "w", True, n)      # a blocked cell is as high as its bush or house: the ground below it counts
            elif (x, y) in way: core.setdefault(q, (16.0 * way[(x, y)] + T[n][2], "d", False, n))
            else: (ringw if k == "w" else ringl).setdefault(q, n)
    xs = [x for x, _ in core]; ys = [y for _, y in core]; x0, y0 = min(xs) - EDGE, min(ys) - EDGE; W, H = max(xs) + EDGE + 1 - x0, max(ys) + EDGE + 1 - y0; S = (H * K, W * K); print("landscape: %d x %d cells, %d x %d texels" % (W, H, S[1], S[0]), flush=True)
    known = np.zeros((H, W), bool); hc = np.zeros((H, W)); kind = np.zeros((H, W), "U1"); seacell = np.zeros((H, W), bool); wall = np.zeros((H, W), bool); land = np.full((H, W), np.nan)
    for (x, y), (h, k, b, n) in core.items(): i = (y - y0, x - x0); known[i] = True; hc[i] = h; kind[i] = k; seacell[i] = k == "w"; wall[i] = b
    # ---- land or sea outside: what the rings say near the rooms, the chosen sides, then the nearest known, with a coast that winds
    for n in R:
        X = [x for x, _ in C[n]]; Y = [y for _, y in C[n]]; a, b, c, d = min(X) + T[n][0], max(X) + T[n][0], min(Y) + T[n][1], max(Y) + T[n][1]
        if SIDES.get(n):
            for y in range(c - 9, d + 10):
                for x in range(a - 16, b + 17):
                    i = (y - y0, x - x0)
                    if 0 <= i[0] < H and 0 <= i[1] < W and not known[i] and (x < a or x > b): land[i] = 1.0 if ("W" if x < a else "E") in SIDES[n] else 0.0
    for q, v in [(q, 0.0) for q in ringw] + [(q, 1.0) for q in ringl]:
        i = (q[1] - y0, q[0] - x0)
        if not known[i] and np.isnan(land[i]) and not SIDES.get(ringw.get(q, ringl.get(q))): land[i] = v
    land[known] = np.where(seacell[known], 0.0, 1.0); far = np.isnan(land); idx = ND.distance_transform_edt(far, return_distances=False, return_indices=True); land = land[tuple(idx)]
    up = lambda a, order=0: ND.zoom(a, K, order=order, mode="nearest", grid_mode=True); big = lambda a: np.kron(a, np.ones((K, K)))
    Kn = big(known) > .5; dk = ND.distance_transform_edt(~Kn) * RES                                        # units to the nearest cell of the rooms
    wx, wy = fbm(S, 90, 3) * 34, fbm(S, 90, 4) * 34; yy, xx = np.meshgrid(np.arange(S[0]), np.arange(S[1]), indexing="ij"); bend = smooth(8, 120, dk)
    L = ND.gaussian_filter(big(land), 7); L = ND.map_coordinates(L, [yy + wy * bend, xx + wx * bend], order=1, mode="nearest") + .16 * fbm(S, 60, 5) * smooth(20, 160, dk)
    # an island: far out everything ends in the sea on the sides that are sea; inland goes on
    # ---- ground of the rooms: rounded terraces.  For every height the cells at least so high, softened and cut again: corners become curves, steps become banks
    fill = ND.distance_transform_edt(~known, return_distances=False, return_indices=True); hn = hc[tuple(fill)]; hw = np.zeros(S); levels = sorted(set(np.round(hc[known], 1))); base = levels[0]; hw += base
    for a, b in zip(levels, levels[1:]):
        m = ND.gaussian_filter(big(hn >= b - .01), 1.35); step = b - a; hw += step * smooth(.5 - .30, .5 + .30, m) if step <= 40 else step * smooth(.40, .60, m)
    # ---- our own land outside
    hill = fbm(S, 150, 11, 5); ridge = fbm(S, 210, 12, 6, .52, True); small = fbm(S, 22, 13, 4); hs = ND.gaussian_filter(big(hn), 26); hs = np.where(dk < 60, hs * smooth(0, 60, dk) + big(hn) * (1 - smooth(0, 60, dk)), hs)
    inland = ND.distance_transform_edt(L > .5) * RES; out = ND.distance_transform_edt(L <= .5) * RES      # units from the coast, both ways
    rise = 34 + 14 * small + 34 * (hill * .5 + .5)                                                          # the first step beside the way: a rock face of 30 to 70
    # the camera stands in the south east: there the land falls away beside the way and only slowly comes up again, in the north and west it rises
    iy, ix = ND.distance_transform_edt(~Kn, return_distances=False, return_indices=True); front = ND.gaussian_filter(((yy - iy) + (xx - ix) > 0).astype(float), 4) * (dk > 0); front = smooth(.35, .75, front) * smooth(620, 240, dk)
    fall = -(30 + 13 * small + 12 * hill) * smooth(2, 15, dk) * smooth(420, 150, dk); rise = rise * (1 - front) + 0 * front
    Lh = np.maximum(hs, SEA + 26) + fall * front + rise * smooth(2, 13 + 6 * small, dk) + smooth(30, 330, dk) * (40 + 64 * hill) * (1 - .92 * front) + smooth(240, 900, dk) * smooth(60, 500, inland) * 520 * ridge ** 1.35
    Lh = np.where((front > .08) & (dk < 70), np.minimum(Lh, hs - 3 * smooth(3, 12, dk)), Lh)      # no needle in the inner corners of the way
    terr = 58.0; q = Lh / terr + .25 * hill; f = q - np.floor(q); step = terr * (np.floor(q) + smooth(.55, .95, f) - .25 * hill); some = smooth(-.1, .5, fbm(S, 120, 14, 3)) * smooth(26, 90, dk) * .85; Lh = Lh * (1 - some) + step * some      # benches: meadows between bands of rock, as in the drawings
    coast = smooth(0, 40 + 34 * (fbm(S, 70, 21) * .5 + .5), inland); beach = smooth(.05, .5, fbm(S, 110, 22)) * smooth(60, 160, dk)      # here the coast is steep, there it runs out flat
    Lh = SEA + 3 + (Lh - SEA - 3) * (coast ** (.35 + 1.5 * beach)); Sh = SEA - 6 - 40 * smooth(0, 90, out) + 5 * small
    Oh = np.where(L > .5, Lh, Sh)
    # needles and little islands before the coast
    r = random.Random(77); stacks = np.full(S, -1e9)
    cand = np.argwhere((out > 70) & (out < 330) & (dk > 90)); spots = []
    for _ in range(4000):
        if len(spots) >= 26 or not len(cand): break
        y, x = cand[r.randrange(len(cand))]
        if all((y - b) ** 2 + (x - a) ** 2 > (170 / RES) ** 2 for b, a, _, _ in spots): spots.append((y, x, r.uniform(16, 46), r.uniform(36, 150)))
    for y, x, rad, hh in spots:
        n = int(rad * 2.4 / RES) + 3; ya, yb, xa, xb = max(0, y - n), min(S[0], y + n), max(0, x - n), min(S[1], x + n); d = np.hypot(yy[ya:yb, xa:xb] - y, xx[ya:yb, xa:xb] - x) * RES * (1 + .30 * small[ya:yb, xa:xb] + .22 * hill[ya:yb, xa:xb]); stacks[ya:yb, xa:xb] = np.maximum(stacks[ya:yb, xa:xb], SEA - 40 + (hh + 40) * (1 - smooth(rad * .45, rad * 1.25, d)) + 7 * small[ya:yb, xa:xb])
    Oh = np.maximum(Oh, stacks)
    mix = smooth(.5, 7, dk); h = hw * (1 - mix) + Oh * mix
    # rock is not smooth: broken faces where it is steep, never where he walks
    gy, gx = np.gradient(h, RES); slope = np.hypot(gx, gy); crag = fbm(S, 9, 31, 3) * 7 + fbm(S, 26, 32, 3, .5, True) * 9; h += crag * smooth(.7, 2.0, ND.gaussian_filter(slope, 1.0)) * smooth(5, 16, dk)
    # ---- paint
    way = big(kind == "d"); wob = fbm(S, 10, 41, 3); way = smooth(.36, .60, ND.gaussian_filter(way, 1.7) + .13 * wob * (way * 0 + 1)); sand = big(kind == "s"); near = (h > SEA - 30) & (h < SEA + 15 + 8 * wob); sand = np.maximum(ND.gaussian_filter(sand, 1.2), near * smooth(1.1, .45, slope) * smooth(6, 30, dk))
    wood = smooth(.05, .45, fbm(S, 75, 51)) * smooth(10, 40, dk) * smooth(.8, .4, slope) * (h > SEA + 30) * smooth(SEA + 520, SEA + 380, h); paint = np.dstack([way, sand, smooth(SEA + 330, SEA + 470, h + 40 * small), wood])
    # ---- plants: those of the rooms on their cells, ours in woods and as single trees; positions in world units
    plants = {"pine": [], "shrub": [], "rock": []}; at = lambda wxu, wyu: (int((wyu / 16 - y0) * K), int((wxu / 16 - x0) * K))
    rnd = random.Random(5); busy = np.zeros((H, W), bool); busy |= known
    for n in R:
        for i in D[n]["items"]:
            k = "pine" if i[0].endswith("Pine.glb") else "shrub" if i[0].endswith("Shrub.glb") else None
            if k is None: continue
            X, Y = i[1] + P[n][0], i[2] + P[n][1]; c = (int(Y // 16 - y0), int(X // 16 - x0))
            if not known[c]: continue
            if k == "pine":      # the straight rows of the blocks of cells become a loose wood: six of ten stay, off their line, of different size
                if rnd.random() < .42: continue
                X += rnd.uniform(-5, 5); Y += rnd.uniform(-5, 5); i = i[:5] + [i[5] * rnd.uniform(.85, 1.35)]
            plants[k].append([round(X, 1), round(Y, 1), round(i[3] + P[n][2], 1), round(i[4]), round(float(i[5]), 2)])
    order = [(y, x) for y in range(2, H - 2) for x in range(2, W - 2) if not known[y, x]]; rnd.shuffle(order)
    for y, x in order:
        i = (y * K + K // 2, x * K + K // 2); w = wood[i]
        if h[i] < SEA + 24 or slope[i] > .62 or busy[y - 1:y + 2, x - 1:x + 2].any() and rnd.random() < .86: continue
        p = .34 * w ** 1.2 + .008
        if rnd.random() < p:
            oy, ox = rnd.uniform(-5, 5), rnd.uniform(-5, 5); j = (min(S[0] - 1, max(0, int(i[0] + oy / RES))), min(S[1] - 1, max(0, int(i[1] + ox / RES)))); busy[y, x] = True; X, Y = (x + x0) * 16 + 8 + ox, (y + y0) * 16 + 8 + oy
            plants["shrub" if rnd.random() < .10 else "pine"].append([round(X, 1), round(Y, 1), round(float(h[j]) - 1.5, 1), rnd.randint(0, 359), round(rnd.uniform(.85, 1.6), 2)])
        elif slope[i] < .5 and rnd.random() < .006: plants["rock"].append([(x + x0) * 16 + 8, (y + y0) * 16 + 8, round(float(h[i]) - 3, 1), rnd.randint(0, 359), round(rnd.uniform(.5, 1.7), 2)])
    o = os.path.join(ASSETS, "landscape"); os.makedirs(o, exist_ok=True); h.astype("<f2").tofile(os.path.join(o, name + ".bin")); Image.fromarray((np.clip(paint, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(o, name + ".png"))
    json.dump(dict(res=RES, x=x0 * 16, y=y0 * 16, w=S[1], h=S[0], sea=SEA, rooms={str(n): P[n] for n in R}, plants=plants), open(os.path.join(o, name + ".json"), "w")); print("landscape: heights %.0f .. %.0f, %s, %.1f MB" % (h.min(), h.max(), {k: len(v) for k, v in plants.items()}, sum(os.path.getsize(os.path.join(o, name + e)) for e in (".bin", ".png", ".json")) / 1e6))
    # how exact the ground is under his feet: middle of every walkable cell
    m = [abs(h[y * K + K // 2, x * K + K // 2] - hc[y, x]) for y in range(H) for x in range(W) if known[y, x] and not wall[y, x]]; print("landscape: under his feet the middle of a cell is off by %.2f on average, %.1f at most (95%%: %.1f)" % (np.mean(m), max(m), np.percentile(m, 95)))
    if os.environ.get("SHOW"):      # shaded picture from above
        gy, gx = np.gradient(h, RES); sl = np.hypot(gx, gy); li = np.clip(.62 + (-gx * .55 - gy * .55) * .55 / np.sqrt(1 + sl ** 2), .15, 1.2)[..., None]; col = np.where((h < SEA)[..., None], np.array([30, 80, 190]) * (1 + np.clip((h - SEA) / 60, -.6, 0))[..., None], np.array([96, 176, 66])); col = np.where(((sl > .9) & (h > SEA))[..., None], np.array([190, 150, 84]), col); col = col * (1 - paint[..., 1:2]) + np.array([232, 210, 150]) * paint[..., 1:2] * (h > SEA)[..., None] + col * paint[..., 1:2] * (h <= SEA)[..., None]; col = col * (1 - paint[..., :1]) + np.array([204, 150, 88]) * paint[..., :1]
        im = Image.fromarray(np.clip(col * li, 0, 255).astype(np.uint8)); px = im.load()
        for X, Y, *_ in plants["pine"]:
            a, b = at(X, Y)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if 0 <= a + dy < S[0] and 0 <= b + dx < S[1]: px[b + dx, a + dy] = (24, 92, 52)
        im.save(os.environ["SHOW"])
if __name__ == "__main__": main(sys.argv[1], [int(x) for x in sys.argv[2:]])
