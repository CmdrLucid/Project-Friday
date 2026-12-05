#!/usr/bin/env python3
"""rocksurvey.py  -- (2026-12-05, user: 'generell fuer Aussenraeume gucken, wo wir noch keine 3D-Form fuer solche Felswaende haben') lists outdoor rooms with
blocked cell STAIRCASES (>= 8 connected blocked cells, >= 3 heights) that no light data shape covers (mesh / box / slab / carve / ground replace ops) and that
are not plant cells (data/plants.json): candidates for rock light shapes like rooms 445 / 449 / 437.  Prints one line per group, most visible faces first.
Check each candidate on the picture (tools/romrender.py + a cell grid) and with night sword pictures (tools/lightedges.py --spots --sword): drawn
terraces / steps / walls / fences are boxes in the drawing too (2026-12-05 sweep: 726, 630..632, 592, 468, 500, 601..603, 610 / 611 were such).
--ledges (2026-12-06, user rec_20261205_2041: Verla 711 sword glow spots on the rock face right of a house; 'die haetten alle durch sein sollen'): the other
kind the staircase test misses: MIDDLE LEDGES = uncovered blocked cells at ONE height h between a higher cell BEHIND (-x / -y, height > h) and a lower
WALKABLE cell in FRONT (+x / +y), reached through blocked cells of height <= h (a flower bed / a house side in front stopped proxy_slope_rooms.py):
the drawn sloped / vertical rock face is a flat ledge for the light, and the sword glow lights its top from above."""
import sys, json, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proxysurvey as PS, blockcat as BC
import os
ROM = open(os.environ.get('LANDSTALKER_ROM', '/home/deck/Documents/NonSteamGames/landstalker/landstalker.md'), 'rb').read()   # the user's own ROM
LP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'light_proxies.json')))['rooms']
PL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'plants.json')))['rooms']
rooms = sorted(set(BC.outdoor_rooms(ROM)) | {493, 494, 495, 496, 497, 543, 544})
LEDGES = '--ledges' in sys.argv
out = []
for room in rooms:
    try: hm = PS.heights(ROM, room)
    except Exception: continue
    cov = set()
    for o in LP.get(str(room), []):
        if o['op'] in ('mesh', 'box', 'slab', 'carve') or (o['op'] == 'ground' and o.get('replace')):
            x0, y0, x1, y1 = o['cells'][:4]
            cov |= {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    plants = [(p[1] / 16, p[2] / 16) for p in PL.get(str(room), [])]
    def nearplant(c): return any(abs(c[0] + .5 - px) < 1.6 and abs(c[1] + .5 - py) < 1.6 for px, py in plants)
    cand = {c for c, (h, b) in hm.items() if b and h >= 2 and h < 15 and c not in cov and not nearplant(c)}
    seen = set()
    for c in cand:
        if c in seen: continue
        grp = []; st = [c]; seen.add(c)
        while st:
            q = st.pop(); grp.append(q)
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (q[0] + d[0], q[1] + d[1])
                if n in cand and n not in seen: seen.add(n); st.append(n)
        hs = {hm[q][0] for q in grp}
        # visible front faces: +x / +y neighbour lower
        faces = sum(1 for q in grp for d in ((1, 0), (0, 1)) if (q[0] + d[0], q[1] + d[1]) in hm and hm[(q[0] + d[0], q[1] + d[1])][0] < hm[q][0])
        if LEDGES:
            def front_lower(q, d):   # walk +x / +y through blocked cells not higher than q: a lower walkable cell?
                n = q
                for _ in range(6):
                    n = (n[0] + d[0], n[1] + d[1])
                    if n not in hm: return False
                    h2, b2 = hm[n]
                    if not b2: return h2 < hm[q][0]
                    if h2 > hm[q][0]: return False
                return False
            mid = [q for q in grp if any((q[0] - d[0], q[1] - d[1]) in hm and hm[(q[0] - d[0], q[1] - d[1])][0] > hm[q][0] and front_lower(q, d) for d in ((1, 0), (0, 1)))]
            if mid:
                xs = [q[0] for q in grp]; ys = [q[1] for q in grp]
                out.append((len(mid), room, len(grp), len(hs), min(xs), min(ys), max(xs), max(ys)))
            continue
        if len(grp) >= 8 and len(hs) >= 3:
            xs = [q[0] for q in grp]; ys = [q[1] for q in grp]
            out.append((faces, room, len(grp), len(hs), min(xs), min(ys), max(xs), max(ys)))
out.sort(reverse=True)
print('rooms checked', len(rooms), 'candidate groups', len(out), 'rooms', len({o[1] for o in out}))
for o in out: print(('ledge cells %3d' if LEDGES else 'faces %3d') % o[0] + ' room %3d cells %3d heights %d box %d,%d..%d,%d' % o[1:])
