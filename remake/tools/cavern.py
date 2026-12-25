#!/usr/bin/env python3
"""cavern.py ROOM ..   -- a great cave round the rooms of a shrine instead of a black nothing (user 2026-12-25: 'die Dungeons sind eher langweilig .. im Vergleich zu draussen .. sollte atmosphaerisch sein'; trial: waterfall shrine 174 .. 182).
The floor of the room stays the approved model (stone slabs), every cell of the map keeps its height.  Round it: a lake that glows, behind the room (north, west) wet walls of rock with ledges, falls and dripstones, in front of it (the
camera stands in the south east) open water with low rocks, far away the other wall.  Writes <assets>/cavern/dun<N>.bin (two float16 a texel of RES units: height, and how it lies while the camera looks from that side) + .json (place, size, lake, falls, stones, mushrooms, shafts of light): LOCAL,
made from dun<N>.json of the player.  godot/cavern.gd draws it.  Needs numpy, scipy."""
import json, math, os, random, sys
import numpy as np
from scipy import ndimage as ND
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from landscape import fbm, smooth
ASSETS = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets"); RES = 4; K = 4; BACK, FRONT = 24, 34; LAKE = -12.0
# What surrounds a dungeon and in which light (user 2026-12-25: 'die anderen genauso').  keep = the drawn walls stay (temple, masonry, tower), the place lies round them; else the cave takes their place (rock right behind the floor).
# low = how far the water (or the clouds) lies below the lowest floor.  Colours = linear r g b.  The waterfall shrine (cave) has none of it: approved as it is.
LOOKS = {
    "swamp": dict(keep=1, inside=1, temple=1, dye=[.150, .130, .045], hewn=1, low=30, far=1.15, falls=0, posts=0, glow=30, vines=70, shafts=2,      # built INTO the mountain (user): raw rock begins right behind and above the temple walls, roots, little light
                   deep_c=[.020, .062, .030], mid_c=[.045, .120, .045], swell_c=[.080, .185, .060], glint_c=[.75, .90, .45], up_c=[.10, .20, .06], moss=.45, fog=[.040, .072, .030], roof=[.026, .040, .020], dark=[.012, .022, .010],
                  ambient=[.72, .76, .60], sun=[1.0, .94, .78], shaft=[.95, .92, .58], mist=[.20, .30, .13], caps=[[.80, .62, .08], [.35, .75, .10], [.85, .40, .06]], dust=[.85, 1.0, .35], tint=[1.18, 1.04, .84]),
    "crypt": dict(keep=1, inside=1, dye=[.165, .145, .055], hewn=1, low=36, far=1.15, falls=0, posts=0, glow=0, vines=26, shafts=1, wisps=8,      # under the ground: earth and rock close in on the masonry
                  deep_c=[.014, .024, .050], mid_c=[.030, .052, .095], swell_c=[.055, .090, .150], glint_c=[.55, .75, 1.0], up_c=[.08, .16, .34], moss=.12, fog=[.030, .046, .084], roof=[.016, .023, .040], dark=[.008, .012, .024],
                  ambient=[.64, .72, .92], sun=[.80, .88, 1.0], shaft=[.62, .78, 1.0], mist=[.30, .38, .56], caps=[[.3, .6, 1.0], [.4, .7, 1.0], [.5, .4, 1.0]], dust=[.60, .80, 1.0], tint=[1.02, .98, 1.02]),
    "thieves": dict(keep=0, low=150, far=.8, falls=1, posts=1, glow=14, vines=60, shafts=3, deep_c=[.010, .070, .070], mid_c=[.020, .130, .120], swell_c=[.040, .200, .170], glint_c=[.60, .95, .80], up_c=[.10, .36, .22], fog=[.050, .070, .040], roof=[.070, .088, .048], dark=[.014, .018, .011],
                  ambient=[.78, .74, .60], sun=[1.0, .93, .78], shaft=[1.0, .90, .60], mist=[.26, .30, .20], caps=[[.60, .75, .12], [.90, .55, .10], [.30, .75, .35]], dust=[1.0, .92, .55], tint=[1.12, 1.02, .78]),
    "nole": dict(keep=0, low=170, far=.8, falls=1, posts=1, glow=34, crystals=1, vines=16, shafts=2, deep_c=[.050, .020, .080], mid_c=[.100, .040, .140], swell_c=[.170, .070, .200], glint_c=[1.0, .70, .95], up_c=[.42, .16, .46], fog=[.075, .036, .062], roof=[.105, .052, .082], dark=[.022, .011, .019],
                 ambient=[.80, .66, .66], sun=[1.0, .86, .72], shaft=[1.0, .78, .58], mist=[.36, .20, .32], caps=[[.85, .25, .95], [.45, .30, 1.0], [1.0, .55, .20]], dust=[1.0, .70, .85], tint=[1.22, .92, .74]),
    "mir": dict(keep=1, inside=1, dye=[.050, .135, .340], hewn=1, cut=1, low=190, far=1.5, cloud=1, falls=0, posts=0, glow=0, vines=0, shafts=1, wisps=9,      # INSIDE a huge tower one climbs (user: no moon, no sky): its masonry goes up into the dark, violet haze in the depth
                deep_c=[.02, .03, .08], mid_c=[.04, .06, .14], swell_c=[.06, .09, .20], glint_c=[.6, .7, 1.0], up_c=[.16, .18, .50], fog=[.036, .040, .100], roof=[.012, .012, .034], dark=[.010, .010, .034],
                ambient=[.62, .66, .96], sun=[.76, .82, 1.0], shaft=[.7, .7, 1.0], mist=[.30, .33, .58], caps=[[.6, .3, 1.0], [.3, .5, 1.0], [.9, .3, .9]], dust=[.80, .75, 1.0], tint=[1.0, 1.0, 1.0])}
def look_of(n):
    if n <= 30: return "swamp"
    if n in (36, 37, 93, 640) or 104 <= n <= 110 or 646 <= n <= 659: return "crypt"
    if 184 <= n <= 225: return "thieves"
    if 144 <= n <= 169: return "nole"
    if 750 <= n <= 784: return "mir"
    return None
ALL = [n for n in range(785) if look_of(n)]
def main(n):
    T = LOOKS.get(look_of(n)); LAKE = globals()["LAKE"]
    D = json.load(open(os.path.join(ASSETS, "rooms", "dun%d.json" % n))); bx, by, bw, bh, _ = D["box"]; C = {(c[0], c[1]): c for c in D["cells"]}; H0 = {}; pit = set(); shut = set()
    inside = lambda x, y: bx <= x < bx + bw and by <= y < by + bh
    for (x, y), c in C.items():
        if c[4] == 7: pit.add((x, y))
        elif n == 180 and c[3] and c[2] == 0: continue      # the basin of the room: open water
        else: H0[(x, y)] = 16.0 * c[2]
    low, hi = 0.0, 0.0
    if T: low = min(H0.values(), default=0.0); hi = max([16.0 * c[2] for c in C.values() if not c[3]], default=low); LAKE = low - T['low']
    keep = bool(T and T['keep']); far_ = T['far'] if T else 1.0; up_ = low - LAKE - 12 if T else 0.0
    if keep: H0.update({(x, y): low for (x, y), c in C.items() if c[3] and (x, y) in H0})      # blocked cells carry the drawn wall or thing: nothing of ours may stick out there
    ways = []
    for e in D["exits"]:             # the ways out go on: into the rock in the north and west, as a causeway through the water in the south and east
        if int(e.get("stairs", 0)): continue
        dx, dy = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]; q = e["cells"]; ways.append(dict(side=e["side"], z=float(e["z"]), x=16 * sum(c[0] for c in q) / len(q) + 8, y=16 * sum(c[1] for c in q) / len(q) + 8, wide=16 * len(q)))
        for c in q:
            for k in range(1, 1 if T and T.get('cloud') else 7): H0.setdefault((c[0] + dx * k, c[1] + dy * k), float(e["z"]))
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
    if T and not keep: deep = np.maximum(left, over) + .22 * warp      # drawn things hang on this wall: it stays near its place
    pool = 34 + 30 * smooth(-.1, .5, f(55, 6))                                # water between the room and the wall, wider and narrower
    gap = smooth(-.15, .25, f(46, 7)); foot = pool * gap                      # .. and here the rock comes right up to the floor
    if T: foot = foot * 0 - 2
    a = deep - foot; tall = 150 + 50 * hill if not T else max(150, hi - low + 110) + 50 * hill; part = .34 + .16 * bay
    wall = tall * (part * smooth(0, 13 + 6 * small, a) + (.62 - part) * smooth(20 + 14 * bay, 40 + 14 * bay, a) + .38 * smooth(62, 120, a)) + 150 * smooth(120, 330, a) + 9 * small + 16 * (pill - .4) * smooth(2, 20, a)
    if T: wall = np.where(a > 0, up_ * smooth(-4, 6, a) + wall, wall)
    bed = LAKE - 34 + 10 * hill; h = np.where(a > 0, np.maximum(bed, LAKE - 30 + (wall + 30) * cut), bed)
    hewn = bool(T and T.get("hewn"))
    if hewn:                     # behind every wall, bent ones too: what lies north or west of the nearest cell of the room
        back = ((iy > yy) | (ix > xx)) & ~((iy < yy) | (ix < xx)); ins_ = (np.maximum.accumulate(Kn, 0) & np.maximum.accumulate(Kn, 1)); back &= ~ins_      # a gap in the middle of the room stays open
        back = ND.binary_opening(back | (left > 0) & (under < 460) | (over > 0) & (right < 460), iterations=2); cut_ = bool(T.get('cut')); b_ = np.where(back, dk - 22 + 4 * small, -9.0); wh = D["box"][4] + 130
        if cut_: h = np.where((back | (left > 0) | (over > 0)) & (dk > 22), low + wh + 260.0, bed)
        else: h = np.where(b_ > 0, np.maximum(bed, LAKE - 30 + (30 - LAKE + max(wh, hi + 40) * (.80 * smooth(0, 10, b_) + .22 * smooth(26 + 14 * bay, 48 + 14 * bay, b_)) + 60 * smooth(50, 130, b_) + 150 * smooth(120, 300, b_) + 16 * (pill - .4) * smooth(2, 20, b_)) * smooth(430, 40, np.maximum(right, under) + 60 * hill)), bed)
    elif keep: h = bed + 0
    far = np.maximum(right, under) + warp; h = np.maximum(h, LAKE - 40 + ((190 + 60 * hill) * far_ + up_) * smooth(190 if hewn else 380, 330 if hewn else 500, far) + 20 * (pill - .3) * smooth(400, 480, far))      # the other shore
    if T and T.get('cut'): h = np.where(far > 260, low + 420.0, h)
    # rocks in the lake: low before the camera
    r = random.Random(seed); stones = np.full(S, -1e9); free = np.argwhere((not (T and T.get('cut'))) & (dk > 34) & (h < LAKE - 14) & (far < 330)); front = (right > -40) | (under > -40)
    for y, x in [free[r.randrange(len(free))] for _ in range(min(60, len(free) // 160))] if len(free) else []:
        rad, hh = r.uniform(7, 26), r.uniform(10, 40); hh = min(hh, max(8, hn[y, x] * .5 + 8)) if front[y, x] else hh; q = int(rad * 2 / RES) + 4; w = (slice(max(0, y - q), y + q), slice(max(0, x - q), x + q)); d = np.hypot(yy[w] - y, xx[w] - x) * RES * (1 + .35 * small[w]) + 5 * (pill[w] - .4)
        stones[w] = np.maximum(stones[w], LAKE - 30 + (30 + hh) * (.6 * (1 - smooth(rad * .7, rad * 1.15, d)) + .4 * (1 - smooth(rad * .3, rad * .7, d))) + 3 * small[w])
    h = np.maximum(h, np.where(dk > 16, stones, -1e9))
    # waterfalls: the rock stands upright behind them, before them is water
    falls = []; tries = []
    for t in range(400 if not T or T['falls'] else 0):
        if r.random() < bw / (bw + bh): x, y, yaw = r.uniform(bx * 16 + 40, (bx + bw) * 16 - 40), by * 16 - 46, 0
        else: x, y, yaw = bx * 16 - 46, r.uniform(by * 16 + 40, (by + bh) * 16 - 40), 90
        if any(math.hypot(x - q["x"], y - q["y"]) < 210 for q in falls) or any(w["side"] in "NW" and math.hypot(x - w["x"], y - w["y"]) < 110 for w in ways): continue
        falls.append(dict(x=round(x), y=round(y), yaw=yaw, top=round(low + r.uniform(150, 215)), size=round(r.uniform(.8, 1.35), 2)))
        if len(falls) >= (3 if bw + bh > 40 else 2): break
    for q in falls:
        al, de = (X - q["x"], q["y"] - Y) if q["yaw"] == 0 else (Y - q["y"], q["x"] - X); wide = 30 * q["size"]; m = smooth(wide + 34, wide + 12, np.abs(al) + 6 * small)
        h = np.where((de < 2) & (de > -60) & (dk > 6), h * (1 - m) + np.minimum(h, bed) * m, h); h = np.where((de >= 2) & (de < 90), h * (1 - m) + np.maximum(h, q["top"] + 8 + 10 * small + .3 * de) * m, h)
        lip = smooth(wide - 6, wide - 16, np.abs(al)) * smooth(0, 6, de); h = np.where((de >= 2) & (de < 90), np.minimum(h, h * (1 - lip) + (q["top"] - 2) * lip), h)      # the bed it comes out of
    # the ways through the wall are gorges, their floor is the floor of the room
    for w in ways:
        if w["side"] not in "NW" or keep: continue
        al, de = (X - w["x"], by * 16 - Y) if w["side"] == "N" else (Y - w["y"], bx * 16 - X); m = smooth(w["wide"] / 2 + 44, w["wide"] / 2 + 14, np.abs(al)) * (de > -4) * smooth(150, 110, de); h = h * (1 - m) + np.maximum(h, w["z"] + 74 + 10 * small + .5 * np.clip(de, 0, 60)) * m      # rock stands round the arch
    # rough where it is steep, layers
    gy, gx = np.gradient(h, RES); slope = np.hypot(gx, gy); steep = smooth(.6, 1.7, ND.gaussian_filter(slope, 1.4)) * (0 if T and T.get('cut') else 1); h += (f(9, 8, 3) * 6 + f(26, 9, 3, .5, True) * 9) * steep * smooth(6, 18, dk)
    lay = 15.0; q = (h + 8 * bay + 5 * small) / lay; v = q - np.floor(q); step = lay * (np.floor(q) + smooth(.35, .85, v)) - 8 * bay - 5 * small; h = np.where(h > LAKE + 4, h + (step - h) * .7 * steep * smooth(8, 20, dk), h)
    # posts of rock with bowls of fire beside the room: warm light against the cold of the water
    posts = []; line = [(bx * 16 + k * 118 + 40, by * 16 - 15) for k in range(int((bw * 16 - 40) // 118) + 1)] + [(bx * 16 - 15, by * 16 + k * 118 + 70) for k in range(int((bh * 16 - 60) // 118) + 1)] + [((bx + bw) * 16 + 15, (by + bh) * 16 - 24), (bx * 16 + 24, (by + bh) * 16 + 15), ((bx + bw) * 16 + 15, by * 16 + 40)]
    if T and not T['posts']: line = []
    for x, y in line:
        i, j = min(S[0] - 1, int((y - y0 * 16) / RES)), min(S[1] - 1, int((x - x0 * 16) / RES))
        if Kn[i, j] or dk[i, j] > 24 or any(math.hypot(x - w["x"], y - w["y"]) < w["wide"] / 2 + 34 for w in ways) or any(math.hypot(x - q["x"], y - q["y"]) < 62 for q in falls): continue
        top = hn[i, j] + 9; d = np.hypot(X - x, Y - y) * (1 + .12 * small); m = smooth(15, 9, d); h = h * (1 - m) + top * m; posts.append([x, y, round(float(top), 1)])
    # the room itself: under its own floor; pits go down into the dark
    inn = np.where(big(hole) > .5, LAKE - 138.0, big(hc) - (18.0 if keep and _flows(n) else 6.0 if keep else 5.0)); out = smooth(1, 7, dk); h = np.where(Kn, inn, h * out + np.where(big(hole)[iy, ix] > .5, np.minimum(h, LAKE - 48), np.minimum(h, hn - 6)) * (1 - out)); post_ = np.zeros(S, bool)
    for x, y, _ in posts: post_ |= np.hypot(X - x, Y - y) < 17
    h = np.where(~post_ & (dk > 0) & (dk < 60) & front & (h > hn - 4), hn - 4, h)      # nothing before the camera stands higher than the floor beside it
    gy, gx = np.gradient(h, RES); slope = np.hypot(gx, gy); at = lambda x, y: (min(S[0] - 1, max(0, int((y - y0 * 16) / RES))), min(S[1] - 1, max(0, int((x - x0 * 16) / RES))))
    pick = lambda mask, k, apart: _pick(np.argwhere(mask), k, apart / RES, r); place = lambda y, x: (round((x + .5) * RES + x0 * 16, 1), round((y + .5) * RES + y0 * 16, 1)); behind = (left > -30) | (over > -30)
    near_ = (dk > 8) & (dk < 210); glow = [[*place(y, x), round(float(h[y, x]), 1), r.randint(0, 359), round(r.uniform(.7, 1.5), 2)] for y, x in pick(near_ & (slope < .55) & (h > LAKE + 3) & (h < low + 190) & (~front | (h < hn + 6)), T['glow'] if T else 46, 26)]
    up = [[*place(y, x), round(float(h[y, x]) - 4, 1), r.randint(0, 359), round(r.uniform(7, 16), 1), round(r.uniform(22, 78), 1)] for y, x in pick((dk > 26) & (dk < 330) & (slope < .8) & behind & (not (T and T.get('cut'))) & (h > LAKE - 30) & (h < low + 150), 60, 24)] if not keep else []
    up += [[*place(y, x), round(float(h[y, x]) - 4, 1), r.randint(0, 359), round(r.uniform(6, 12), 1), round(r.uniform(12, 30), 1)] for y, x in pick((dk > 50) & (dk < 330) & front & ~behind & (not (T and T.get('cut'))) & (h > LAKE - 60) & (h < LAKE + 8), 26, 34)]
    down = [[*place(y, x), round(low + max(0, hi - low - 90) + r.uniform(235, 300), 1), r.randint(0, 359), round(r.uniform(9, 22), 1), round(r.uniform(50, 135), 1)] for y, x in pick((deep > -20) & (deep < 120) & (cut > .5), 40, 30)] if (not keep or hewn) and not (T and T.get('cut')) else []
    vines = [[*place(y, x), round(float(h[y, x]), 1), round(math.degrees(math.atan2(-gx[y, x], -gy[y, x]))), round(r.uniform(24, 70), 1)] for y, x in pick((slope > 1.6) & (h > low + 40) & (h < low + 170) & (dk > 6) & (dk < 130) & behind, T['vines'] if T else 70, 20)] if not keep or hewn else []
    shaft = [[round(q["x"] + (0 if q["yaw"] == 0 else 40)), round(q["y"] + (40 if q["yaw"] == 0 else 0)), 1.0] for q in falls[:2]] + [[round((bx + bw * r.uniform(.35, .6)) * 16), round((by + bh * r.uniform(.35, .6)) * 16), .8]]
    more = {}
    if T:
        cx, cy = (bx + bw / 2) * 16, (by + bh / 2) * 16; shaft = [q[:2] + [.8] for q in shaft]
        for _ in range(60):
            if len(shaft) >= T["shafts"]: break
            q = [round(r.uniform(bx * 16, (bx + bw) * 16)), round(r.uniform(by * 16, (by + bh) * 16)), .7]
            if all(math.hypot(q[0] - v[0], q[1] - v[1]) > 130 for v in shaft): shaft.append(q)
        shaft = shaft[:T["shafts"]]
        wisps = []
        for _ in range(200):
            if len(wisps) >= T.get("wisps", 0): break
            x, y = r.uniform(bx * 16 - 200, (bx + bw) * 16 + 160), r.uniform(by * 16 - 200, (by + bh) * 16 + 160); a_, b_ = at(x, y)
            if dk[a_, b_] > 40 and all(math.hypot(x - q[0], y - q[1]) > 120 for q in wisps): wisps.append([round(x), round(y), round(max(LAKE + 16, low - 40) + r.uniform(0, 60 if T.get('cut') else 24))])
        more = dict(look=T, name=look_of(n), low=low, hi=hi, wisps=wisps)
    lake = ["".join("." if hole[y, x] or ND_near(hole, y, x) else "~" for x in range(W)) for y in range(H)]
    o = os.path.join(ASSETS, "cavern"); os.makedirs(o, exist_ok=True); hold = np.where(Kn, h, np.minimum(h, np.maximum(hn - 3 - 3.0 * np.maximum(0, dk - 12), LAKE - 26)));      # how the rock lies when the camera stands behind it
    np.dstack([h, hold]).astype("<f2").tofile(os.path.join(o, "dun%d.bin" % n))
    if keep:
        more["halls"] = _halls(n); vines = [v for v in vines if v[2] > D["box"][4] + 40] if hewn else vines; top_ = max([t for q in more["halls"] for t in q["tops"]], default=0)
        for q in more["halls"]:          # growth that hangs over the cornice, where the drawn wall is as high as that
            u = q["u0"] + r.uniform(20, 70)
            while T["vines"] and u < q["u1"] - 14:
                if q["tops"][min(len(q["tops"]) - 1, int((u - q["u0"]) / 8))] > top_ - 20: a_ = q["wall"][0] == "N"; vines.append([round(u if a_ else q["plane"] + 9, 1), round(q["plane"] + 9 if a_ else u, 1), round(top_ + 8, 1), 0 if a_ else 90, round(r.uniform(16, 44), 1)])
                u += r.uniform(55, 150) * (1 if T["vines"] > 50 else 1.8)
    json.dump(dict(more, res=RES, x=x0 * 16, y=y0 * 16, w=S[1], h=S[0], lake=LAKE, water=lake, falls=falls, glow=glow, up=up, down=down, vines=vines, shafts=shaft, posts=posts, ways=ways, box=[bx * 16, by * 16, (bx + bw) * 16, (by + bh) * 16]), open(os.path.join(o, "dun%d.json" % n), "w"))
    print("cavern %d: %d x %d texels, heights %.0f .. %.0f, falls %d, mushrooms %d, dripstones %d + %d, vines %d, ways %d, fires %d" % (n, S[1], S[0], h.min(), h.max(), len(falls), len(glow), len(up), len(down), len(vines), len(ways), len(posts)))
    if os.environ.get("SHOW"):
        from PIL import Image
        li = np.clip(.62 + (-gx - gy) * .3 / np.sqrt(1 + slope ** 2), .15, 1.2)[..., None]; col = np.where((h < LAKE)[..., None], np.array([20, 110, 130]), np.array([120, 140, 120])); col = np.where((Kn)[..., None], np.array([210, 200, 160]), col); Image.fromarray(np.clip(col * li, 0, 255).astype(np.uint8)).save(os.environ["SHOW"] % n)
def _halls(n):      # what is built on top of the drawn walls in the north and west, measured from their models: per wall the plane, where it begins and ends, how high it is in every 8 units (steps and gaps are bricked up to one line)
    import struct
    out = []
    for s in "NW":
        for k in [""] + [str(i) for i in range(2, 9)]:
            f = os.path.join(ASSETS, "dungeon_rooms", "Dun%d_Wall%s%s.glb" % (n, s, k))
            if not os.path.exists(f): continue
            b = open(f, "rb").read(); l = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + l]); B = b[28 + l:]; pts = []
            for nd in j["nodes"]:
                for p in j["meshes"][nd["mesh"]]["primitives"] if "mesh" in nd else []:
                    if "scale" in nd or "rotation" in nd: continue
                    a = j["accessors"][p["attributes"]["POSITION"]]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); st = v.get("byteStride", 12)
                    name = j["materials"][p["material"]]["name"] if "material" in p else ""
                    if not any(q in name for q in ("brick", "timber", "plaster", "block", "coping", "small")): continue
                    pts.append(np.frombuffer(B, np.uint8)[o:o + st * a["count"]].reshape(a["count"], -1)[:, :12].copy().view("<f4").reshape(-1, 3) + np.array(nd.get("translation", [0, 0, 0])))
            if not pts: continue
            P = np.concatenate(pts); u, pl = (P[:, 0], P[:, 2]) if s == "N" else (P[:, 2], P[:, 0]); y = P[:, 1]; u0, u1 = float(u.min()), float(u.max()); m = max(1, int(round((u1 - u0) / 8))); tops = []
            if u1 - u0 < 20: continue
            for i in range(m):
                q = (u >= u0 + i * (u1 - u0) / m - 9) & (u <= u0 + (i + 1) * (u1 - u0) / m + 9); tops.append(round(float(y[q].max()), 1) if q.any() else None)
            last = float(y.min())
            for i, t in enumerate(tops): last = tops[i] = last if t is None else t
            hi = y > np.percentile(y, 40); out.append(dict(wall=s + k, u0=round(u0, 1), u1=round(u1, 1), plane=round(float(np.percentile(pl[hi], 50)), 1), back=round(float(pl.min()), 1), low=round(float(y.min()), 1), tops=tops))
    return out
def _flows(n):      # has the floor water of its own?  then the rock below keeps away from it (the water shader foams where it is shallow)
    f = os.path.join(ASSETS, "dungeon_rooms", "Dun%d_Floor.glb" % n)
    return os.path.exists(f) and b'"flow_' in open(f, "rb").read(200000)
def ND_near(hole, y, x): return hole[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any()
def _pick(cand, k, apart, r):
    out = []
    for _ in range(k * 60):
        if len(out) >= k or not len(cand): break
        y, x = cand[r.randrange(len(cand))]
        if all((y - a) ** 2 + (x - b) ** 2 > apart ** 2 for a, b in out): out.append((int(y), int(x)))
    return out
if __name__ == "__main__":
    for a in ([str(n) for n in ALL] if sys.argv[1:] == ["all"] else sys.argv[1:]):
        if os.path.exists(os.path.join(ASSETS, "rooms", "dun%s.json" % a)): main(int(a))
