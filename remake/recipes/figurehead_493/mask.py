#!/usr/bin/env python3
"""mask.py DIR : the ship figurehead's own pixels (rooms 493..497) from DIR/layerA.png of
`remake/tools/rom_picture.py ROM 493 960 620 96 120 DIR` -> DIR/mask.json [[U, V, kind], ...] (U, V room picture; kind 's' statue, 'w' sword) + a character map.
Statue = the grey stone colours + black outline pixels touching them; sword = the gold / orange pixels left of the stem (U < 990) in the hands' band.
Local only (ROM-derived, never in git)."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "landstalker", "tools"))
import lightspot as L
D = sys.argv[1]; U0, V0 = 960, 620
w, h, ch, px = L.png_read(os.path.join(D, "layerA.png"))
def col(x, y):
    if not (0 <= x < w and 0 <= y < h): return None
    q = (y * w + x) * ch; return tuple(px[q:q + 3]) if px[q + 3] else None
GREY = {(144, 144, 144), (72, 72, 72), (216, 216, 216)}; GOLD = {(180, 108, 36), (216, 180, 36), (252, 108, 0)}
out = {}
for y in range(30, 110):
    for x in range(10, 70):
        c = col(x, y); U, V = U0 + x, V0 + y
        if c in GREY: out[(U, V)] = "s"
        elif c in GOLD and U < 990 and 675 <= V <= 694: out[(U, V)] = "w"
for y in range(30, 110):
    for x in range(10, 70):
        if col(x, y) == (0, 0, 0) and (U0 + x, V0 + y) not in out and any(out.get((U0 + x + dx, V0 + y + dy)) == "s" for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): out[(U0 + x, V0 + y)] = "o"
def ship(U, V):   # grey ship parts in the window that are not the statue (read on the character map): the stem post's highlight line (U 995 / 1000 above V 675),
    # the bow rail's grey line + dots (V 684..686 right of the wing), the rail at V 705 and a stray pixel at (1015, 698)
    return (V < 675 and U >= 992) or (684 <= V <= 686 and U >= 1009) or U >= 1022 or (V == 698 and U >= 1012) or (U, V) == (983, 658)
out = {k: v for k, v in out.items() if not ship(*k)}
json.dump([[u, v, k] for (u, v), k in sorted(out.items())], open(os.path.join(D, "mask.json"), "w"))
us = [k[0] for k in out]; vs = [k[1] for k in out]
print("mask: %d px (statue %d, outline %d, sword %d), U %d..%d V %d..%d" % (len(out), sum(1 for k in out.values() if k == "s"), sum(1 for k in out.values() if k == "o"), sum(1 for k in out.values() if k == "w"), min(us), max(us), min(vs), max(vs)))
for V in range(min(vs), max(vs) + 1): print("%d %s" % (V, "".join({"s": "#", "o": "+", "w": "/"}.get(out.get((U, V)), ".") for U in range(min(us), max(us) + 1))))
