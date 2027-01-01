#!/usr/bin/env python3
"""plants_as_drawn.py [ROOM ..] [--write] [--orig DIR] [--sheet DIR]: the plants of the room files (rooms/out<N>.json) after the DRAWING of the room (user 2026-12-31).
The leaves on top of a cell tell what stands there, in every room the same (measured on 15 600 plants): share of light green .21 to .27 = fir, .07 to .10 = bush, grass / earth / rock less or none in pattern.
  - a fir or bush of the file on a cell in plain sight where neither the picture nor the measured list (landstalker/data/plants.json) has one goes (fir in a bare rock face: 486, 481)
  + a shut cell in plain sight that shows a fir and has none in the file gets it, at the height of the firs beside it
  ~ a bush of the file that is drawn as a fir becomes one
Hidden cells stay as they are.  Not touched: the garden of the castle (31 32) and the Greenmaze ("planted", done by hand 2026-12-31).  Afterwards: rooms.py install, land.sh."""
import collections, glob, json, os, sys
import plant_check as P
import rooms
GARDEN = {31, 32}
def rooms_done(): return GARDEN | {int(v) for f in glob.glob(os.path.join(P.GIT, "land_*.json")) for v in json.load(open(f)).get("planted", [])}
def mine_of_others(n, seen={}):
    """cells of room n that belong to the map of a neighbour (488: its lower wood is the one of 483)"""
    if not seen:
        w = {int(k): v for k, v in json.load(open(os.path.join(P.GIT, "world.json"))).items()}; seen["w"] = w; seen["c"] = collections.defaultdict(set)
        for f in glob.glob(os.path.join(P.GIT, "out*.json")):
            m = int(os.path.basename(f)[3:-5]); c = os.path.join(P.GIT, "room%d_cells.json" % m)
            if m in w and os.path.exists(c):
                for q in json.load(open(c))["cells"]: seen["c"][q[0] + w[m][0] // 16, q[1] + w[m][1] // 16].add(m)
    w = seen["w"].get(n, (0, 0)); return {(x - w[0] // 16, y - w[1] // 16) for (x, y), v in seen["c"].items() if v - {n}}
def main():
    write = "--write" in sys.argv; sheet = P.arg("--sheet", None); PL = json.load(open(os.path.join(P.HERE, "..", "..", "landstalker", "data", "plants.json")))["rooms"]; skip = rooms_done(); T = collections.Counter()
    want = [int(a) for a in sys.argv[1:] if a.isdigit()] or sorted(int(os.path.basename(f)[3:-5]) for f in glob.glob(os.path.join(P.GIT, "out*.json")))
    for n in want:
        f = os.path.join(P.GIT, "out%d.json" % n); c = os.path.join(P.GIT, "room%d_cells.json" % n); im = P.drawing(n)
        if n in skip or im is None or not os.path.exists(c): continue
        raw = open(f).read(); d = json.loads(raw); C = {(q[0], q[1]): (q[2], q[3], q[4] if len(q) > 4 else "") for q in json.load(open(c))["cells"]}; g = {(q[0], q[1]): q for q in d["ground"]}
        dr = {(int((q[1] - 200) // 16), int((q[2] - 200) // 16)): q[0] for q in PL.get(str(n), [])}; at = lambda i: (int(i[1] // 16), int(i[2] // 16))
        L = {k: P.look(im, C, k) for k in C}; plant = lambda i: i[0].endswith(("Pine.glb", "Shrub.glb")); low = [P.spot((q[1] - 200) / 16, (q[2] - 200) / 16, q[3]) for q in PL.get(str(n), []) if q[0] == "bush"]; F = {at(i): i for i in d["items"] if plant(i)}; out = []; new = []; bush = []; hollow = []; turn = []; odd = []
        for k, i in list(F.items()):
            if k not in C or L[k][0]: continue
            s = L[k][1]; fir = i[0].endswith("Pine.glb"); known = k in dr
            up = not C[k][1] and k in g and C[k][0] > g[k][3]      # he can stand on it: the plant is what carries him
            if up and not fir and (L[k][2] > .45 or any(abs(u - P.spot(*k, 0)[0]) < 5 and 10 < v - P.spot(k[0], k[1], 16 * C[k][0])[1] < 44 for u, v in low)): continue
            if not fir and s >= .18 and C[k][1]: i[0] = i[0].replace("Shrub.glb", "Pine.glb"); turn.append(k)
            elif not known and s < (.05 if fir else .03):
                out.append(k)
                if up and C[k][0] - g[k][3] < 1.5: g[k][3] = C[k][0]      # nothing drawn and yet he stands higher than our ground: the ground is as high as he stands
            elif not known and fir and s < .18: odd.append((k, round(s, 2)))
        drawn_ = {k for k in F if k in C and not L[k][0] and k not in set(out)} | set(dr)
        for k, i in F.items():      # hidden in the drawing, and no drawn plant within three cells: nobody has ever seen one there (610: two firs behind a roof)
            if k in C and L[k][0] and C[k][1] and k not in out and not any(max(abs(k[0] - q[0]), abs(k[1] - q[1])) <= 3 for q in drawn_): out.append(k)
        gone = set(out); d["items"] = [i for i in d["items"] if not (plant(i) and at(i) in gone)]; pine = {k for k, i in F.items() if i[0].endswith("Pine.glb")} - gone; busy = {at(i) for i in d["items"]}
        # the foot of a drawn fir lies 34 to 43 points under the top of its cell (13 000 firs), so every measured foot belongs to one fir: a place on the picture that a fir of the file explains already is none that lacks one (425: sparse wood, every cell between two firs shows leaves)
        feet = [P.spot((q[1] - 200) / 16, (q[2] - 200) / 16, q[3]) for q in PL.get(str(n), []) if q[0] in ("pine", "small")]; top = lambda k: P.spot(k[0], k[1], 16 * C[k][0]); fits = lambda k: [j for j, (u, v) in enumerate(feet) if abs(u - top(k)[0]) < 4 and 33 < v - top(k)[1] < 44]
        used = {j for k in pine if k in C for j in fits(k)}
        for k in C:
            if k in busy or k not in g or L[k][0] or g[k][2] in "wso": continue
            if not C[k][1]:
                if C[k][0] - g[k][3] not in (1, 2): continue
                if C[k][0] - g[k][3] == 1 and .065 <= L[k][1] <= .115 and L[k][2] > .66: d["items"].append(["massan_square/Shrub.glb", k[0] * 16 + 8, k[1] * 16 + 8, 16 * g[k][3], (37 * k[0] + 91 * k[1]) % 360, 1]); bush.append(k); continue      # he can stand on it, and it shows the leaves of a bush
            if L[k][1] < .2 or P.look_yellow(im, C, k) > .2: continue
            j = [j for j in fits(k) if j not in used]
            if not j: odd.append((k, "no foot", round(L[k][1], 2))); continue
            used.update(j); h = max(0, min(g[k][3], C[k][0] - 2)); g[k][3] = h; g[k][2] = "g"; new.append(k)
            d["items"].append(["massan_square/Pine.glb", k[0] * 16 + 8, k[1] * 16 + 8, 16 * h, (37 * k[0] + 91 * k[1]) % 360, 1])
        box = d.get("inner", [0, -1, 0, -1]); now = {at(i) for i in d["items"]}
        for q in PL.get(str(n), []):      # a wood in a hollow he never enters: the walk map has holes there, the first import left it out (475: some forty firs between the bends of the way)
            k = (int((q[1] - 200) // 16), int((q[2] - 200) // 16))
            if q[0] == "bigtree" or k in C or k in now or k not in g or g[k][2] != "g" or abs(g[k][3] - q[3] / 16) > 3 or not (box[0] <= k[0] <= box[1] and box[2] <= k[1] <= box[3]) or k in mine_of_others(n): continue
            now.add(k); hollow.append(k); d["items"].append(["massan_square/%s.glb" % ("Shrub" if q[0] == "bush" else "Pine"), k[0] * 16 + 8, k[1] * 16 + 8, 16 * g[k][3], (37 * k[0] + 91 * k[1]) % 360, 1])
        miss = len(feet) - len(used); T["feet"] += len(feet); T["unexplained"] += miss
        T.update(hollow=len(hollow), out=len(out), new=len(new), bush=len(bush), turn=len(turn), odd=len(odd))
        if out or new or turn or bush or hollow: print("%4d  hollow + %2d  bush + %2d  - %3d %s  + %3d %s  ~ %d  odd %d  feet without a fir %d of %d %s" % (n, len(hollow), len(bush), len(out), out[:4], len(new), new[:4], len(turn), len(odd), miss, len(feet), odd[:2]))
        if sheet:
            from PIL import Image, ImageDraw
            import numpy as np
            I = Image.fromarray(im.astype(np.uint8)); w = ImageDraw.Draw(I)
            for l, col in ((out, (255, 0, 0)), (new, (0, 200, 255)), (bush, (255, 255, 255)), (turn, (255, 0, 255)), ([o[0] for o in odd], (255, 255, 0))):
                for k in l: u, v = P.spot(k[0] + .5, k[1] + .5, 16 * C[k][0]); w.ellipse((u - 4, v - 4, u + 4, v + 4), fill=col, outline=(0, 0, 0))
            a = np.argwhere(im.sum(2) > 40); I.crop((a[:, 1].min(), a[:, 0].min(), a[:, 1].max() + 1, a[:, 0].max() + 1)).save(os.path.join(sheet, "d%d.png" % n))
        if write and (out or new or turn or bush or hollow): open(f, "w").write(rooms.dump(d))
    print("plants_as_drawn:", dict(T), "written" if write else "(report only)")
if __name__ == "__main__": main()
