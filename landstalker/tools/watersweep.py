#!/usr/bin/env python3
"""watersweep.py DUMPDIR [rooms]  -- LAKES IN SEVERAL LEVELS (2026-11-28 water sweep of all rooms, user: 'black in the water at some times of day', room 481).
Input: light height dumps (LANDSTALKER_LT_DUMPFILE=DIR/lt tools/proxysurvey.py ROM ROOMS --run OUT; only rooms whose drawing shows water are worth it:
blue pixels > 3000 in tools/phantomcheck.picture). Per light water area ('w' cells, >= 12, level <= 96): the DRAWN water level = measured at the shore
(walkable cell with the water in front: grass edge -> first blue pixel straight below; >= 5 points, 70 % agreeing) or the area's most common level;
then every void ($4000) / barrier ($41xx-$43xx) / margin (-32768) cell in the area's box +- 4 whose diamond at that level is drawn water (5 sample points)
and whose light height differs = a step face / box shadow on the drawn water. One line per area; SWEEP_HITS=file appends 'room level x y h kind'.
Check every hit room on the picture (outline the hits) before a water op: blue cave palettes (283) and the black margin (175) give false hits; class B
zones / ship meshes own their cells (475, 493). Fixed with it: 481 (16 / 8 / 24 -> 0), 183 (192 / 112 blocks -> 0), 632 (moat 32..128 -> 8),
610 / 611 (sea around the lighthouse 24 -> 8), 468 (sea blocks 48..80 -> 8). Local test aid (ROM pictures stay on the Deck)."""
import os, re, sys, statistics
from collections import Counter
sys.path.insert(0, '/home/deck/ProjectL/landstalker/tools')
import phantomcheck
ROM = open('/home/deck/Documents/NonSteamGames/landstalker/landstalker.md', 'rb').read()
d = sys.argv[1]; want = set(map(int, sys.argv[2].split(','))) if len(sys.argv) > 2 else None
OUT = os.environ.get('SWEEP_HITS')
P = lambda cx, cy, z: (16 * (cx - cy) + 1184, 8 * (cx + cy) - z)
for fn in sorted(os.listdir(d), key=lambda f: int(re.findall(r'\d+', f)[-1])):
    room = int(re.findall(r'\d+', fn)[-1])
    if want and room not in want: continue
    D = [l.split() for l in open(os.path.join(d, fn)) if l.strip()]
    H = {}; W = set(); WD = {}
    for y, row in enumerate(D):
        for x, c in enumerate(row):
            h, word = c.split(':'); w = h.endswith('w'); h = int(h.rstrip('w'))
            H[(x, y)] = h; WD[(x, y)] = int(word, 16)
            if w and h != -32768 and h <= 96: W.add((x, y))
    if not W: continue
    rgb, m = phantomcheck.picture(ROM, room); IH, IW = rgb.shape[:2]
    def blue(u, v):
        u = int(u); v = int(v)
        if not (0 <= v < IH and 0 <= u < IW): return None
        r, g, b = map(int, rgb[v, u]); return b > r + 40 and b > g + 10
    seen = set(); done = set()
    for c0 in sorted(W):
        if c0 in seen: continue
        comp = []; st = [c0]; seen.add(c0)
        while st:
            c = st.pop(); comp.append(c)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0] + dx, c[1] + dy)
                if n in W and n not in seen: seen.add(n); st.append(n)
        if len(comp) < 12: continue
        meas = []
        for (wx, wy) in comp:
            for sx, sy, ed in ((wx, wy - 1, 'y'), (wx - 1, wy, 'x')):
                s = (sx, sy); v0 = WD.get(s, 0)
                if s in W or H.get(s, -32768) == -32768 or not v0 or (v0 >> 8) & 0x60 or v0 == 0x4000: continue
                h = H[s]; offs = []
                for t in (0.25, 0.5, 0.75):
                    if ed == 'y': u, v = 16 * (sx - sy - 1) + 1184 + t * 16, 8 * (sx + sy + 1) - h + t * 8
                    else: u, v = 16 * (sx + 1 - sy) + 1184 - t * 16, 8 * (sx + 1 + sy) - h + t * 8
                    if blue(u, v - 2) is not False: continue
                    f = next((k for k in range(0, 120) if blue(u, v + k)), None)
                    if f is not None: offs.append(h - f)
                if len(offs) >= 2: meas.append(statistics.median(offs))
        lv = Counter(H[c] for c in comp); common = lv.most_common(1)[0][0]
        if len(meas) >= 5 and sum(abs(z - statistics.median(meas)) <= 6 for z in meas) >= 0.7 * len(meas):
            zm = statistics.median(meas); zw = common if abs(common - zm) <= 8 else round(zm / 8) * 8; src = 'shore %.0f' % zm
        else: zw = common; src = 'common'
        xs = [c[0] for c in comp]; ys = [c[1] for c in comp]; hits = Counter(); cells = []
        for y in range(min(ys) - 4, max(ys) + 5):
            for x in range(min(xs) - 4, max(xs) + 5):
                if (x, y) in done or (x, y) not in H: continue
                h = H[(x, y)]; wd = WD[(x, y)]
                if h == zw: continue
                kind = 'margin' if h == -32768 else 'void' if wd == 0x4000 else 'barrier' if (wd & 0xFF00) in (0x4200, 0x4100, 0x4300) else None
                if kind is None: continue
                if all(blue(*P(x + a, y + b, zw)) for a, b in ((.5, .5), (.2, .5), (.8, .5), (.5, .2), (.5, .8))):
                    hits[kind] += 1; cells.append((x, y, h, kind)); done.add((x, y))
        if hits:
            big = sum(1 for c in cells if c[3] != 'margin' and abs(c[2] - zw) >= 16)
            print("room %3d  water %4d (%s, %d cells, levels %s)  hits %s  >=16 off: %d" % (room, zw, src, len(comp), dict(lv.most_common(5)), dict(hits), big))
            if OUT:
                with open(OUT, 'a') as f:
                    for c in cells: f.write("%d %d %d %d %d %s\n" % (room, zw, c[0], c[1], c[2], c[3]))
