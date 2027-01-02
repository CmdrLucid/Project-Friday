#!/usr/bin/env python3
"""map_check.py NAME ROOM [ROOM ..]  -- our room files (remake/rooms/dun<N>.json) against the picture of the original, by numbers (the pictures of `compare.py NAME ..`, lktest/NAME/originals).
Tells for every room: floor where the original is black, drawn ground or walls we have nothing for (place in cells at the height of the floor beside it), walls of ours where the original is black, and walls whose upper edge lies elsewhere.
A point of the picture: U = x - y + 1184, V = (x + y) / 2 + 192 - z (units)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PY = os.path.expanduser("~/Project-Friday-Test/hdvenv/bin/python3")
try:
    import numpy as np
    from PIL import Image, ImageDraw
    from scipy import ndimage as ND
except ImportError: os.execv(PY, [PY, "-B"] + sys.argv)
def check(name, n):
    p = os.path.expanduser("~/Project-Friday-Test/lktest/%s/originals/%d.png" % (name, n)); D = json.load(open(os.path.join(HERE, "..", "..", "rooms", "dun%d.json" % n)))
    a = np.asarray(Image.open(p).convert("RGBA")); ink = ND.binary_closing(a[..., 3] > 0, iterations=3); h_, w_ = ink.shape; C = {(c[0], c[1]): c for c in D["cells"]}; out = []
    U = lambda x, y: x - y + 1184; V = lambda x, y, z: (x + y) / 2 + 192 - z
    def share(x, y, z, r=3): u, v = int(U(x, y)), int(V(x, y, z)); q = ink[max(v - r, 0):v + r + 1, max(u - r, 0):u + r + 1]; return q.mean() if q.size else 0.0
    bare = [k for k, c in C.items() if c[5] not in "ob" and share(16 * k[0] + 8, 16 * k[1] + 8, 16 * c[2]) < .2]
    if bare: out.append("floor over black: " + " ".join("%d,%d" % k for k in sorted(bare)[:24]) + (" .. %d" % len(bare) if len(bare) > 24 else ""))
    m = Image.new("L", (w_, h_)); d = ImageDraw.Draw(m); pt = lambda x, y, z: (U(x, y), V(x, y, z))
    for (x, y), c in C.items():
        z = 16 * c[2]; x0, y0, x1, y1 = 16 * x, 16 * y, 16 * x + 16, 16 * y + 16; low = z - 400
        d.polygon([pt(x0, y0, z), pt(x1, y0, z), pt(x1, y1, z), pt(x0, y1, z)], fill=255); d.polygon([pt(x0, y1, z), pt(x1, y1, z), pt(x1, y1, low), pt(x0, y1, low)], fill=255); d.polygon([pt(x1, y0, z), pt(x1, y1, z), pt(x1, y1, low), pt(x1, y0, low)], fill=255)
    for e in D["exits"]:
        for c in e["cells"]:
            dx, dy = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]
            for k in range(1, 4): x0, y0 = 16 * (c[0] + k * dx), 16 * (c[1] + k * dy); z = e["z"]; d.polygon([pt(x0, y0, z), pt(x0 + 16, y0, z), pt(x0 + 16, y0 + 16, z), pt(x0, y0 + 16, z)], fill=255)
    for r in D.get("runs", []):
        side, line, f, t, top = r[:5]; nm = r[8] if len(r) > 8 else side
        if side not in "NW": continue
        P = (lambda s, z: (s, 16 * line, z)) if side == "N" else (lambda s, z: (16 * line, s, z)); d.polygon([pt(*P(16 * f, top)), pt(*P(16 * t, top)), pt(*P(16 * t, -200)), pt(*P(16 * f, -200))], fill=255); black, tops = [], []
        for i in range(f, t):
            c = C.get((i, line) if side == "N" else (line, i)); z0 = 16 * c[2] if c else 0
            zs = np.arange(z0 + 10, top - 4, 6.0); s = [share(*P(16 * i + 8, z), 2) for z in zs]
            if len(s) and np.mean(s) < .25: black.append(i)
            hi = [z for z in np.arange(z0 + 4, top + 120, 2.0) if share(*P(16 * i + 8, z), 1) > .5]
            if hi: tops.append(max(hi) + 2)
        if black: out.append("wall %s (line %d, %d .. %d) over black at %s" % (nm, line, f, t, " ".join(map(str, black))))
        if tops and abs(np.median(tops) - top) > 12: out.append("wall %s top %d, drawn up to about %d" % (nm, top, np.median(tops)))
    left = ND.binary_opening(ink & (ND.maximum_filter(np.asarray(m), 9) == 0), iterations=3); lab, k = ND.label(left)
    for i, s in enumerate(ND.find_objects(lab)):
        size = int((lab[s] == i + 1).sum())
        if size < 400: continue
        v, u = (s[0].start + s[0].stop) / 2, (s[1].start + s[1].stop) / 2; x, y = (2 * (v - 192) + (u - 1184)) / 32, (2 * (v - 192) - (u - 1184)) / 32
        out.append("drawn, not in our room: %d points, U %d..%d V %d..%d (cell %.1f, %.1f at height 0)" % (size, s[1].start, s[1].stop, s[0].start, s[0].stop, x, y))
    return out
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    for a in sys.argv[2:]:
        try: o = check(sys.argv[1], int(a))
        except FileNotFoundError as x: o = ["no " + str(x.filename)]
        print("%s: %s" % (a, "ok" if not o else "")); [print("   ", l) for l in o]
