#!/usr/bin/env python3
"""plant_check.py [ROOM ..] [--orig DIR] [--sheet DIR] [--assets DIR]: every bush and fir of the finished island against the DRAWING of its room (user 2026-12-31: 'Pflanzen stehen nicht an der richtigen Stelle').
A plant counts as drawn when the measured list (landstalker/data/plants.json) has one within a cell and a half, or when the top of its cell shows the leaves in the picture of the ROM (light green of the firs and bushes).
  OWN    = on a cell of the room whose drawn top is in plain sight and shows none (grass, earth, tulips, paving, wall)
  ?      = the cell is hidden behind something drawn: cannot be judged
  LOST   = drawn (measured list) and no plant whose foot lies there in the picture (8 x 12 points; the same point of the picture may be another cell at another height)
--orig = pictures from rom_picture.py (DIR/o<room>/full.png; LOCAL, never in git), --sheet writes the drawing with marks (red OWN, green drawn, yellow hidden, blue LOST) there."""
import collections, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); GIT = os.path.join(HERE, "..", "rooms")
def arg(k, d): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
A = os.path.expanduser(arg("--assets", os.environ.get("LANDSTALKER_REMAKE_ASSETS") or "~/.landstalker_remake/assets")); O = os.path.expanduser(arg("--orig", "~/Project-Friday-Test/lktest/pflanzen31/orig")); SHEET = arg("--sheet", None)
def drawing(n):
    from PIL import Image
    f = "%s/o%s/" % (O, n)
    if not os.path.exists(f + "full.png"): return None
    return np.array(Image.open(f + "full.png").convert("RGB")).astype(int)
def spot(x, y, z): return 16 * (x - y) + 1184, 8 * (x + y + 24) - z      # cells, units
def look(im, C, k):
    """(hidden, light green, dark green, black) of the diamond on top of the cell"""
    x, y = k; h = C[k][0]; hid = any(C.get((x + a, y + a + e), (-99, 0))[0] >= h + a for a in range(1, 14) for e in (0, -1, 1)); u, v = spot(x, y + 0, 16 * h); v += 8; P = []
    for dv in range(-6, 7):
        for du in range(-14, 15):
            if abs(du) / 16 + abs(dv) / 8 < .85 and 0 <= v + dv < im.shape[0] and 0 <= u + du < im.shape[1]: P.append(im[v + dv, u + du])
    if not P: return True, 0., 0., 1.
    r, g, b = np.array(P).T; return hid, float(((g > 150) & (g > r * 1.25)).mean()), float(((g <= 150) & (g > r * 1.1) & (g > 30)).mean()), float((r + g + b < 40).mean())
def look_yellow(im, C, k):
    """share of rock / earth yellow of the diamond on top of the cell"""
    u, v = spot(k[0], k[1], 16 * C[k][0]); v += 8; P = [im[v + b, u + a] for b in range(-6, 7) for a in range(-14, 15) if abs(a) / 16 + abs(b) / 8 < .85 and 0 <= v + b < im.shape[0] and 0 <= u + a < im.shape[1]]
    r, g, b = np.array(P).T if P else np.ones((3, 1)); return float(((r > g * 1.12) & (r > 80)).mean())
def main():
    D = json.load(open(A + "/landscape/insel.json")); B = json.load(open(os.path.join(HERE, "..", "godot", "rooms", "bushes.json"))); PL = json.load(open(os.path.join(HERE, "..", "..", "landstalker", "data", "plants.json")))["rooms"]
    R = D["rooms"]; want = [a for a in sys.argv[1:] if a.isdigit()] or sorted(R, key=int); core = {}; C = {}
    for n in R:
        p = os.path.join(GIT, "room%s_cells.json" % n)
        if not os.path.exists(p): continue
        C[n] = {(q[0], q[1]): (q[2], q[3], q[4] if len(q) > 4 else "") for q in json.load(open(p))["cells"]}
        for k in C[n]: core.setdefault((k[0] + R[n][0] // 16, k[1] + R[n][1] // 16), []).append(n)
    here = collections.defaultdict(list)
    for k in ("pine", "shrub"):
        for q in D["plants"][k]:
            for n in core.get((int(q[0] // 16), int(q[1] // 16)), ()): here[n].append((k, q[0] - R[n][0], q[1] - R[n][1], q[2] - R[n][2], "land" + ("%d" % q[5] if len(q) > 5 else "-")))
    for n, l in B.items(): here[n] += [("shrub", c[0] * 16 + 8, c[1] * 16 + 8, c[2], "list") for c in l]
    total = collections.Counter(); out = {}
    for n in want:
        if n not in C: continue
        im = drawing(n); dr = [((q[1] - 200) / 16, (q[2] - 200) / 16, q[0], q[3]) for q in PL.get(n, [])]; c = collections.Counter(); marks = []; own = []
        f = json.load(open(os.path.join(GIT, "out%s.json" % n))); listed = {(int(i[1] // 16), int(i[2] // 16)) for i in f["items"] if i[0].endswith(("Pine.glb", "Shrub.glb"))}
        for kind, x, y, z, src in here[n]:
            k = (int(x // 16), int(y // 16))
            if any(abs(q[0] - x / 16 + .5) < 1.5 and abs(q[1] - y / 16 + .5) < 1.5 for q in dr): t = "drawn"
            elif im is None or k not in C[n]: t = "?"
            else:
                l = look(im, C[n], k); t = "?" if l[0] or l[3] > .6 else "drawn" if l[1] >= .2 or kind == "shrub" and (.065 <= l[1] <= .115 and l[2] > .66 or not C[n][k][1] and l[2] > .45) else "OWN"
            c[t] += 1; marks.append((t, x, y, z))
            if t == "OWN": own.append((kind, k, src, C[n][k][1], C[n][k][2], "file" if k in listed else "-", round(l[1], 2)))
        P = [spot(x / 16, y / 16, z) for _, x, y, z, _ in here[n]]; foot = lambda q: spot(q[0], q[1], q[3]); lost = [q for q in dr if q[2] != "bigtree" and not any(abs(foot(q)[0] - a) < 9 and abs(foot(q)[1] - b) < 13 for a, b in P)]; c["LOST"] = len(lost); total.update(c); out[n] = {"own": own, "lost": [(q[2], round(q[0], 1), round(q[1], 1)) for q in lost]}
        if c["OWN"] or c["LOST"]: print("%4s drawn %3d  OWN %3d  ? %3d  LOST %3d | OWN from %s" % (n, c["drawn"], c["OWN"], c["?"], c["LOST"], dict(collections.Counter("%s %s %s %s" % (o[0], o[2], "shut" if o[3] else "open", o[5]) for o in own))))
        if SHEET and im is not None:
            from PIL import Image, ImageDraw
            I = Image.fromarray(im.astype(np.uint8)); w = ImageDraw.Draw(I)
            for t, x, y, z in marks + [("LOST", q[0] * 16 + 8, q[1] * 16 + 8, q[3]) for q in lost]:
                u, v = spot(x / 16, y / 16, z); col = {"OWN": (255, 0, 0), "drawn": (0, 255, 0), "?": (255, 255, 0), "LOST": (0, 120, 255)}[t]; w.ellipse((u - 4, v - 9, u + 4, v - 1), fill=col, outline=(0, 0, 0))
            a = np.argwhere(im.sum(2) > 40); I.crop((a[:, 1].min(), a[:, 0].min(), a[:, 1].max() + 1, a[:, 0].max() + 1)).save(os.path.join(SHEET, "p%s.png" % n))
    print("plant_check:", dict(total)); json.dump(out, open(os.path.join(os.path.dirname(O), "plant_check.json"), "w"))
if __name__ == "__main__": main()
