#!/usr/bin/env python3
"""walls.py NAME ROOM [ROOM ..]  -- the back walls (N, W) of an inside room of the original UNROLLED, seen straight from the front, one point = one unit (2027-01-02: pillars, skulls, plates and demon pictures of King Nole's palace were read off this way
and written into the key `dress` of the room files; wall tops can be read off too).  Needs the pictures of compare.py NAME in ~/Project-Friday-Test/lktest/NAME/originals.  -> NAME/walls.png with a ruler every 16 units, and the drawn height of every wall beside ours.
front(im, run, z0, z1) gives the wall as an array; equal things are found by comparing a piece of one wall with all others (same side only, N and W are drawn apart): fraction of equal points > .6, steps of 8 along, 4 up."""
import json, os, sys
PY = os.path.expanduser("~/Project-Friday-Test/hdvenv/bin/python3")
try: from PIL import Image, ImageDraw; import numpy as np
except ImportError: import subprocess; sys.exit(subprocess.run([PY, "-B"] + sys.argv).returncode)
ROOMS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "rooms", "dun%d.json")
def front(im, run, z0, z1):      # run = [side, line, a, b, ..] of the room file; U = x - y + 1184, V = (x + y) / 2 + 192 - z
    side, line, a, b = run[:4]; i = np.arange(16 * (b - a))[None, :]; z = (z1 - 1 - np.arange(z1 - z0))[:, None]
    x, y = (16 * a + i, np.full_like(i, 16 * line)) if side == "N" else (np.full_like(i, 16 * line), 16 * b - 1 - i)      # W: from the south to the north end, as it is seen
    v = (x + y) // 2 + 192 - z; u = np.broadcast_to(x - y + 1184, v.shape); ok = (u >= 0) & (u < im.shape[1]) & (v >= 0) & (v < im.shape[0]); o = np.zeros(v.shape + (3,), int); o[ok] = im[v[ok], u[ok]]; return o
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    T = os.path.expanduser("~/Project-Friday-Test/lktest/%s/" % sys.argv[1]); out = []
    for n in map(int, sys.argv[2:]):
        im = np.array(Image.open(T + "originals/%d.png" % n).convert("RGB")).astype(int); d = json.load(open(ROOMS % n)); low = 16 * min(c[2] for c in d["cells"])
        for r in d["runs"]:
            if r[0] not in "NW": continue
            lit = front(im, r, -16, 320).sum(2) > 0; q = np.nonzero(lit.mean(1) > .25)[0]; top = 320 - int(q[0]) if len(q) else 0; name = r[8] if len(r) > 8 else r[0]; print(n, name, "drawn top", top, "ours", r[4])
            out.append(("%d %s" % (n, name), Image.fromarray(front(im, r, low, max(top, low + 16)).astype("uint8")).resize((16 * (r[3] - r[2]) * 3, (max(top, low + 16) - low) * 3), 0)))
    s = Image.new("RGB", (max(i.width for _, i in out) + 4, sum(i.height + 28 for _, i in out)), (60, 0, 0)); g = ImageDraw.Draw(s); y = 0
    for t, i in out:
        g.text((2, y), t, fill="yellow"); [g.text((x, y + 13), str(x // 3), fill="white") for x in range(0, i.width, 48)]; s.paste(i, (0, y + 26)); y += i.height + 28
    s.save(T + "walls.png"); print(T + "walls.png", s.size)
