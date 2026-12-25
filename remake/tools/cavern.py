#!/usr/bin/env python3
"""cavern.py ROOM ..   -- a great cave round the rooms of a shrine instead of a black nothing (user 2026-12-25: 'die Dungeons sind eher langweilig .. im Vergleich zu draussen .. sollte atmosphaerisch sein'; trial: waterfall shrine 174 .. 182).
The floor of the room stays the approved model (stone slabs), every cell of the map keeps its height.  Round it: a lake that glows, behind the room (north, west) wet walls of rock with ledges, falls and dripstones, in front of it (the
camera stands in the south east) open water with low rocks, far away the other wall.  Writes <assets>/cavern/dun<N>.bin (two float16 a texel of RES units: height, how low it may sink before the camera) + .json (place, size, lake, falls, stones, mushrooms, shafts of light): LOCAL,
made from dun<N>.json of the player.  godot/cavern.gd draws it.  Needs numpy, scipy."""
import json, math, os, random, sys
import numpy as np
from scipy import ndimage as ND
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from landscape import fbm, smooth
ASSETS = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets"); RES = 4; K = 4; BACK, FRONT = 24, 34; LAKE = -12.0
def main(n):
    D = json.load(open(os.path.join(ASSETS, "rooms", "dun%d.json" % n))); bx, by, bw, bh, _ = D["box"]; C = {(c[0], c[1]): c for c in D["cells"]}; H0 = {}; pit = set(); shut = set()
    inside = lambda x, y: bx <= x < bx + bw and by <= y < by + bh
    for (x, y), c in C.items():
        if c[4] == 7: pit.add((x, y))
        elif n == 180 and c[3] and c[2] == 0: continue      # the basin of the room: open water
        else: H0[(x, y)] = 16.0 * c[2]
    ways = []
    for e in D["exits"]:             # the ways out go on: into the rock in the north and west, as a causeway through the water in the south and east
        if int(e.get("stairs", 0)): continue
        dx, dy = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]; q = e["cells"]; ways.append(dict(side=e["side"], z=float(e["z"]), x=16 * sum(c[0] for c in q) / len(q) + 8, y=16 * sum(c[1] for c in q) / len(q) + 8, wide=16 * len(q)))
        for c in q:
            for k in range(1, 7): H0.setdefault((c[0] + dx * k, c[1] + dy * k), float(e["z"]))
    x0, y0 = bx - BACK, by - BACK; W, H = bw + BACK + FRONT, bh + BACK + FRONT; S = (H * K, W * K); seed = 1000 + n; f = lambda size, k, *a: fbm(S, size, seed + k, *a)
    known = np.zeros((H, W), bool); hc = np.zeros((H, W)); hole = np.zeros((H, W), bool)
    for (x, y), h in H0.items():
        if 0 <= y - y0 < H and 0 <= x - x0 < W: known[y - y0, x - x0] = True; hc[y - y0, x - x0] = h
    for x, y in pit: hole[y - y0, x - x0] = True
    big = lambda a: np.kron(a, np.ones((K, K))); Kn = big(known | hole) > .5; dk, (iy, ix) = ND.distance_transform_edt(~Kn, return_indices=True); dk = dk * RES; yy, xx = np.meshgrid(np.arange(S[0]), np.arange(S[1]), indexing="ij")
    hn = big(np.where(hole, 0, hc))[iy, ix]; X, Y = (xx + .5) * RES + x0 * 16, (yy + .5) * RES + y0 * 16
    # behind = north and west of the room; measured from the box, not from the nearest cell, so the wall is one great bow
    left, over = bx * 16 - X, by * 16 - Y; right, under = X - (bx + bw) * 16, Y - (by + bh) * 16; warp = 26 * f(60, 1); hill, small, pill, bay = f(70, 2), f(14, 3), f(17, 4, 3, .5, True), f(40, 5)
    deep = np.maximum(left, over) + warp                                      # units into the wall
    side_ = np.maximum(right * (over > -60), under * (left > -60)); cut = smooth(250, 40, np.maximum(right, under) + 70 * f(80, 11) + .35 * np.maximum(deep, 0))       # the wall runs out beside the room
    pool = 34 + 30 * smooth(-.1, .5, f(55, 6))                                # water between the room and the wall, wider and narrower
    gap = smooth(-.15, .25, f(46, 7)); foot = pool * gap                      # .. and here the rock comes right up to the floor
    a = deep - foot; tall = 150 + 50 * hill; part = .34 + .16 * bay
    wall = tall * (part * smooth(0, 13 + 6 * small, a) + (.62 - part) * smooth(20 + 14 * bay, 40 + 14 * bay, a) + .38 * smooth(62, 120, a)) + 150 * smooth(120, 330, a) + 9 * small + 16 * (pill - .4) * smooth(2, 20, a)
    bed = LAKE - 34 + 10 * hill; h = np.where(a > 0, np.maximum(bed, LAKE - 30 + (wall + 30) * cut), bed)
    far = np.maximum(right, under) + warp; h = np.maximum(h, LAKE - 40 + (190 + 60 * hill) * smooth(380, 500, far) + 20 * (pill - .3) * smooth(400, 480, far))      # the other shore
    # rocks in the lake: low before the camera
    r = random.Random(seed); stones = np.full(S, -1e9); free = np.argwhere((dk > 34) & (h < LAKE - 14) & (far < 330)); front = (right > -40) | (under > -40)
    for y, x in [free[r.randrange(len(free))] for _ in range(min(60, len(free) // 160))] if len(free) else []:
        rad, hh = r.uniform(7, 26), r.uniform(10, 40); hh = min(hh, max(8, hn[y, x] * .5 + 8)) if front[y, x] else hh; q = int(rad * 2 / RES) + 4; w = (slice(max(0, y - q), y + q), slice(max(0, x - q), x + q)); d = np.hypot(yy[w] - y, xx[w] - x) * RES * (1 + .35 * small[w]) + 5 * (pill[w] - .4)
        stones[w] = np.maximum(stones[w], LAKE - 30 + (30 + hh) * (.6 * (1 - smooth(rad * .7, rad * 1.15, d)) + .4 * (1 - smooth(rad * .3, rad * .7, d))) + 3 * small[w])
    h = np.maximum(h, np.where(dk > 16, stones, -1e9))
    # waterfalls: the rock stands upright behind them, before them is water
    falls = []; tries = []
    for t in range(400):
        if r.random() < bw / (bw + bh): x, y, yaw = r.uniform(bx * 16 + 40, (bx + bw) * 16 - 40), by * 16 - 46, 0
        else: x, y, yaw = bx * 16 - 46, r.uniform(by * 16 + 40, (by + bh) * 16 - 40), 90
        if any(math.hypot(x - q["x"], y - q["y"]) < 210 for q in falls) or any(w["side"] in "NW" and math.hypot(x - w["x"], y - w["y"]) < 110 for w in ways): continue
        falls.append(dict(x=round(x), y=round(y), yaw=yaw, top=round(r.uniform(150, 215)), size=round(r.uniform(.8, 1.35), 2)))
        if len(falls) >= (3 if bw + bh > 40 else 2): break
    for q in falls:
        al, de = (X - q["x"], q["y"] - Y) if q["yaw"] == 0 else (Y - q["y"], q["x"] - X); wide = 30 * q["size"]; m = smooth(wide + 34, wide + 12, np.abs(al) + 6 * small)
        h = np.where((de < 2) & (de > -60) & (dk > 6), h * (1 - m) + np.minimum(h, bed) * m, h); h = np.where((de >= 2) & (de < 90), h * (1 - m) + np.maximum(h, q["top"] + 8 + 10 * small + .3 * de) * m, h)
        lip = smooth(wide - 6, wide - 16, np.abs(al)) * smooth(0, 6, de); h = np.where((de >= 2) & (de < 90), np.minimum(h, h * (1 - lip) + (q["top"] - 2) * lip), h)      # the bed it comes out of
    # the ways through the wall are gorges, their floor is the floor of the room
    for w in ways:
        if w["side"] not in "NW": continue
        al, de = (X - w["x"], by * 16 - Y) if w["side"] == "N" else (Y - w["y"], bx * 16 - X); m = smooth(w["wide"] / 2 + 44, w["wide"] / 2 + 14, np.abs(al)) * (de > -4) * smooth(150, 110, de); h = h * (1 - m) + np.maximum(h, w["z"] + 74 + 10 * small + .5 * np.clip(de, 0, 60)) * m      # rock stands round the arch
    # rough where it is steep, layers
    gy, gx = np.gradient(h, RES); slope = np.hypot(gx, gy); steep = smooth(.6, 1.7, ND.gaussian_filter(slope, 1.4)); h += (f(9, 8, 3) * 6 + f(26, 9, 3, .5, True) * 9) * steep * smooth(6, 18, dk)
    lay = 15.0; q = (h + 8 * bay + 5 * small) / lay; v = q - np.floor(q); step = lay * (np.floor(q) + smooth(.35, .85, v)) - 8 * bay - 5 * small; h = np.where(h > LAKE + 4, h + (step - h) * .7 * steep * smooth(8, 20, dk), h)
    # posts of rock with bowls of fire beside the room: warm light against the cold of the water
    posts = []; line = [(bx * 16 + k * 118 + 40, by * 16 - 15) for k in range(int((bw * 16 - 40) // 118) + 1)] + [(bx * 16 - 15, by * 16 + k * 118 + 70) for k in range(int((bh * 16 - 60) // 118) + 1)] + [((bx + bw) * 16 + 15, (by + bh) * 16 - 24), (bx * 16 + 24, (by + bh) * 16 + 15), ((bx + bw) * 16 + 15, by * 16 + 40)]
    for x, y in line:
        i, j = min(S[0] - 1, int((y - y0 * 16) / RES)), min(S[1] - 1, int((x - x0 * 16) / RES))
        if Kn[i, j] or dk[i, j] > 24 or any(math.hypot(x - w["x"], y - w["y"]) < w["wide"] / 2 + 34 for w in ways) or any(math.hypot(x - q["x"], y - q["y"]) < 62 for q in falls): continue
        top = hn[i, j] + 9; d = np.hypot(X - x, Y - y) * (1 + .12 * small); m = smooth(15, 9, d); h = h * (1 - m) + top * m; posts.append([x, y, round(float(top), 1)])
    # the room itself: under its own floor; pits go down into the dark
    inn = np.where(big(hole) > .5, -150.0, big(hc) - 5.0); out = smooth(1, 7, dk); h = np.where(Kn, inn, h * out + np.where(big(hole)[iy, ix] > .5, np.minimum(h, -60), np.minimum(h, hn - 6)) * (1 - out)); post_ = np.zeros(S, bool)
    for x, y, _ in posts: post_ |= np.hypot(X - x, Y - y) < 17
    h = np.where(~post_ & (dk > 0) & (dk < 60) & front & (h > hn - 4), hn - 4, h)      # nothing before the camera stands higher than the floor beside it
    gy, gx = np.gradient(h, RES); slope = np.hypot(gx, gy); at = lambda x, y: (min(S[0] - 1, max(0, int((y - y0 * 16) / RES))), min(S[1] - 1, max(0, int((x - x0 * 16) / RES))))
    pick = lambda mask, k, apart: _pick(np.argwhere(mask), k, apart / RES, r); place = lambda y, x: (round((x + .5) * RES + x0 * 16, 1), round((y + .5) * RES + y0 * 16, 1)); behind = (left > -30) | (over > -30)
    near_ = (dk > 8) & (dk < 210); glow = [[*place(y, x), round(float(h[y, x]), 1), r.randint(0, 359), round(r.uniform(.7, 1.5), 2)] for y, x in pick(near_ & (slope < .55) & (h > LAKE + 3) & (h < 190) & (~front | (h < hn + 6)), 46, 26)]
    up = [[*place(y, x), round(float(h[y, x]) - 4, 1), r.randint(0, 359), round(r.uniform(7, 16), 1), round(r.uniform(22, 78), 1)] for y, x in pick((dk > 26) & (dk < 330) & (slope < .8) & behind & (h > LAKE - 30) & (h < 150), 60, 24)]
    up += [[*place(y, x), round(float(h[y, x]) - 4, 1), r.randint(0, 359), round(r.uniform(6, 12), 1), round(r.uniform(12, 30), 1)] for y, x in pick((dk > 50) & (dk < 330) & front & ~behind & (h > LAKE - 60) & (h < LAKE + 8), 26, 34)]
    down = [[*place(y, x), round(r.uniform(235, 300), 1), r.randint(0, 359), round(r.uniform(9, 22), 1), round(r.uniform(50, 135), 1)] for y, x in pick((deep > -20) & (deep < 120) & (cut > .5), 40, 30)]
    vines = [[*place(y, x), round(float(h[y, x]), 1), round(math.degrees(math.atan2(-gx[y, x], -gy[y, x]))), round(r.uniform(24, 70), 1)] for y, x in pick((slope > 1.6) & (h > 40) & (h < 170) & (dk > 6) & (dk < 130) & behind, 70, 20)]
    shaft = [[round(q["x"] + (0 if q["yaw"] == 0 else 40)), round(q["y"] + (40 if q["yaw"] == 0 else 0)), 1.0] for q in falls[:2]] + [[round((bx + bw * r.uniform(.35, .6)) * 16), round((by + bh * r.uniform(.35, .6)) * 16), .8]]
    lake = ["".join("." if hole[y, x] or ND_near(hole, y, x) else "~" for x in range(W)) for y in range(H)]
    o = os.path.join(ASSETS, "cavern"); os.makedirs(o, exist_ok=True); hold = np.where(dk < 7, np.minimum(h, hn), -900.0); np.dstack([h, hold]).astype("<f2").tofile(os.path.join(o, "dun%d.bin" % n))
    json.dump(dict(res=RES, x=x0 * 16, y=y0 * 16, w=S[1], h=S[0], lake=LAKE, water=lake, falls=falls, glow=glow, up=up, down=down, vines=vines, shafts=shaft, posts=posts, ways=ways, box=[bx * 16, by * 16, (bx + bw) * 16, (by + bh) * 16]), open(os.path.join(o, "dun%d.json" % n), "w"))
    print("cavern %d: %d x %d texels, heights %.0f .. %.0f, falls %d, mushrooms %d, dripstones %d + %d, vines %d, ways %d, fires %d" % (n, S[1], S[0], h.min(), h.max(), len(falls), len(glow), len(up), len(down), len(vines), len(ways), len(posts)))
    if os.environ.get("SHOW"):
        from PIL import Image
        li = np.clip(.62 + (-gx - gy) * .3 / np.sqrt(1 + slope ** 2), .15, 1.2)[..., None]; col = np.where((h < LAKE)[..., None], np.array([20, 110, 130]), np.array([120, 140, 120])); col = np.where((Kn)[..., None], np.array([210, 200, 160]), col); Image.fromarray(np.clip(col * li, 0, 255).astype(np.uint8)).save(os.environ["SHOW"] % n)
def ND_near(hole, y, x): return hole[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any()
def _pick(cand, k, apart, r):
    out = []
    for _ in range(k * 60):
        if len(out) >= k or not len(cand): break
        y, x = cand[r.randrange(len(cand))]
        if all((y - a) ** 2 + (x - b) ** 2 > apart ** 2 for a, b in out): out.append((int(y), int(x)))
    return out
if __name__ == "__main__":
    for a in sys.argv[1:]: main(int(a))
