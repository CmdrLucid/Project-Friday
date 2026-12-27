#!/usr/bin/env python3
"""drawn_tops.py ROM ROOM .. [--write]: what the top of every cell of an outdoor room is made of, earth or grass, read from the picture of the original (rom_picture.py) and put into remake/rooms/out<N>.json (ground, kind d / g).
Only cells one sees there: nothing taller stands before them (the lens looks from the south east), no fir or bush on them; water, sand, quays and paving stay as they are.  User 2026-12-27: junctions with a gap in the way (451),
plateaus of earth that were a meadow (485), steps whose tops belong to the way.  Also says where the ground of a shut cell without a plant lies below the top the walk map knows (rock drawn too low) and lifts it."""
import json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import rooms
R = os.path.join(HERE, "..", "rooms")
def run(rom, n, write, lift=True):
    with tempfile.TemporaryDirectory() as t: subprocess.run([sys.executable, os.path.join(HERE, "rom_picture.py"), rom, str(n), "0", "0", "2368", "1600", t], check=True, capture_output=True); I = np.array(Image.open(os.path.join(t, "full.png")).convert("RGB")).astype(int)
    po = os.path.join(R, "out%d.json" % n); d = json.load(open(po)); C = {(c[0], c[1]): (c[2], bool(c[3])) for c in json.load(open(os.path.join(R, "room%d_cells.json" % n)))["cells"]}; P = {(int(i[1] // 16), int(i[2] // 16)) for i in d["items"]}; to = {"d": 0, "g": 0}; up = 0; L = [json.load(open(os.path.join(R, f))) for f in os.listdir(R) if f.startswith("land_")]; wide = {v for j in L for v in j.get("dam", [])}
    for q in d["ground"]:
        k = (q[0], q[1])
        if k not in C or k in P or q[2] not in "gdr": continue
        h, b = C[k]
        if any(C.get((k[0] + a, k[1] + a + e), (-99,))[0] >= h + a for a in range(1, 14) for e in (0, -1, 1) if a or e): continue      # hidden
        u, v = (k[0] - k[1]) * 16 + 1184, (k[0] + k[1]) * 8 + 8 + 192 - h * 16
        if not (4 <= v < 1596 and 8 <= u < 2360): continue
        w = I[v - 3:v + 4, u - 7:u + 8].reshape(-1, 3); r, g, bl = w.T
        if (w.sum(1) < 30).mean() > .4: continue
        tree = (g > 150).mean() > .12 and (g > r * 1.25).mean() > .35      # the light green of a fir or bush, grass is dark
        if tree: continue      # (firs that the list lacks are NOT added: bushes look alike, and he may jump over bushes; 567 569 lost ways)
        if b and q[3] < h < 14 and lift: q[3] = h; up += 1      # 15 = the unseen barriers at the edges of many rooms; --nolift where even lower ones stand before a way (468 469)
        kind = "d" if ((r > g * 1.12) & (r > 80) & (bl < r * .66)).mean() > .55 else "g" if (g > r * 1.12).mean() > .55 else q[2]
        if q[2] == "r" and kind == "d" or n in wide and q[2] == "d": continue      # a face of rock is as yellow as a way; ways made wider by wide_ways.py lie where firs were drawn
        if kind != q[2]: q[2] = kind; to[kind] += 1
    print("drawn_tops: %d: %d cells became earth, %d grass, %d rocks lifted to their top" % (n, to["d"], to["g"], up))
    if write: open(po, "w").write(rooms.dump(d))
if __name__ == "__main__":
    a = sys.argv[1:]
    for n in a[1:]:
        if n.isdigit(): run(a[0], int(n), "--write" in a, "--nolift" not in a)
