#!/usr/bin/env python3
"""world.py [positions | map ROOM ...]  -- the outdoor rooms as ONE land (user 2026-12-25: 'mehr zusammenhaengende Karten wie in Ocarina of Time', with filler land between the rooms).
Every exit of a room lies on the exit of the next one, so the place of each room in the world follows from remake/rooms/out<N>.json alone.  43 rooms hang together; two round ways do not close (641 / 637 by 182, 134; 447 / 448 by 40).
positions   writes remake/rooms/world.json: room -> [x, y, z] of its zero in the world (units; room 424 = 0, 0, 0)
map ROOM .. a picture from above (WORLD_OUT, default ./world_map.png): the cells of the rooms, their rings, what overlaps and what is empty"""
import collections, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GIT = os.path.join(HERE, "..", "rooms"); FILE = os.path.join(GIT, "world.json"); START = 424
def load(n): return json.load(open(os.path.join(GIT, "out%d.json" % n)))
def cells(n):
    p = os.path.join(GIT, "room%d_cells.json" % n); return {(q[0], q[1]): (q[2], q[3]) for q in json.load(open(p))["cells"]} if os.path.exists(p) else {}
def rooms(): return sorted(int(m[1]) for m in (re.match(r"out(\d+)\.json$", f) for f in os.listdir(GIT)) if m)
def links():
    D = {n: load(n) for n in rooms()}; L = collections.defaultdict(list)
    for a, d in D.items():
        for e in d["exits"]:
            b = e.get("to")
            if b not in D or e.get("door"): continue      # through a door (638 / 639): the two do not touch, each has its own place
            back = [q for q in D[b]["exits"] if q.get("to") == a and q["dir"][0] == -e["dir"][0] and q["dir"][1] == -e["dir"][1]]
            if not back: continue
            same = [q for q in d["exits"] if q.get("to") == b and q["dir"] == e["dir"]]; k = same.index(e); q = sorted(back, key=lambda q: (q["at"][1], q["at"][0]))[min(sorted(range(len(same)), key=lambda i: (same[i]["at"][1], same[i]["at"][0])).index(k), len(back) - 1)]      # two ways between the same rooms: in their order
            L[a].append((b, (e["at"][0] - q["at"][0], e["at"][1] - q["at"][1], e["z"] - q["z"])))
    return L
# lands that no way under the open sky joins with the rest: the first room of each has its place by hand, after the island map (HD map of the inns: Verla south west, Destel north west, the lake shrine
# below the volcano, the Greenmaze in the north between Mercator and Massan).  Room -> [x, y, z]; also from remake/rooms/land_<area>.json "anchors"
ANCHORS = {}
for _f in sorted(glob.glob(os.path.join(GIT, "land_*.json"))): ANCHORS.update({int(k): v for k, v in json.load(open(_f)).get("anchors", {}).items()})
def positions():
    L = links(); P = {START: (0, 0, 0)}; todo = [START]; open_ = []
    for n, v in ANCHORS.items():
        if n in L or os.path.exists(os.path.join(GIT, "out%d.json" % n)): P[n] = tuple(v); todo.append(n)
    while todo:
        a = todo.pop(0)
        for b, s in L[a]:
            p = tuple(round(P[a][i] + s[i]) for i in range(3)); p = (round(p[0] / 16) * 16, round(p[1] / 16) * 16, round(p[2] / 16) * 16)      # on the grid of the cells
            if b not in P: P[b] = p; todo.append(b)
            elif max(abs(P[b][i] - p[i]) for i in range(3)) > 16: open_.append((a, b, [P[b][i] - p[i] for i in range(3)]))
    return P, open_
def picture(R, out):
    from PIL import Image, ImageDraw
    P = {int(k): v for k, v in json.load(open(FILE)).items()}; S = 5; T = {n: (P[n][0] // 16, P[n][1] // 16, P[n][2] // 16) for n in R}; core = {}; ring = collections.defaultdict(list)
    for n in R:
        d = load(n); c = cells(n); w = {(q[0], q[1]) for q in d.get("way", [])}
        for x, y, k, h in d["ground"]: (core if (x, y) in c or (x, y) in w else ring).__setitem__((x + T[n][0], y + T[n][1]), (n, k, h + T[n][2])) if (x, y) in c or (x, y) in w else ring[(x + T[n][0], y + T[n][1])].append((n, k, h + T[n][2]))
    A = list(core) + list(ring); x0, x1 = min(x for x, _ in A), max(x for x, _ in A); y0, y1 = min(y for _, y in A), max(y for _, y in A); im = Image.new("RGB", ((x1 - x0 + 1) * S, (y1 - y0 + 1) * S), (24, 24, 28)); dr = ImageDraw.Draw(im); clash = 0; Hs = [h for _, _, h in core.values()]; lo, hi = min(Hs), max(Hs)
    for k, v in ring.items():
        if k in core: continue
        c = {"w": (30, 70, 150), "r": (90, 80, 60), "g": (40, 70, 40), "d": (80, 60, 40), "s": (120, 110, 70)}.get(v[0][1], (70, 70, 70))
        if len(v) > 1: c = (150, 60, 150) if len({(a[1] == "w", a[2]) for a in v}) > 1 else (90, 60, 100); clash += 1
        dr.rectangle(((k[0] - x0) * S, (k[1] - y0) * S, (k[0] - x0) * S + S - 1, (k[1] - y0) * S + S - 1), fill=c)
    for k, (n, t, h) in core.items():
        f = .55 + .45 * (h - lo) / max(1, hi - lo); c = {"w": (60, 130, 230), "r": (200, 170, 110), "d": (220, 160, 90), "s": (235, 215, 150)}.get(t, (110, 200, 90)); dr.rectangle(((k[0] - x0) * S, (k[1] - y0) * S, (k[0] - x0) * S + S - 1, (k[1] - y0) * S + S - 1), fill=tuple(int(q * f) for q in c))
    for n in R: b = [k for k, v in core.items() if v[0] == n] or [(P[n][0] / 16 + 10, P[n][1] / 16 + 10)]; dr.text(((sum(x for x, _ in b) / len(b) - x0) * S, (sum(y for _, y in b) / len(b) - y0) * S), str(n), fill=(255, 255, 255))
    im.save(out); print("world: %d rooms, %d x %d cells, ring cells of two rooms: %d, picture %s" % (len(R), x1 - x0 + 1, y1 - y0 + 1, clash, out))
if __name__ == "__main__":
    a = sys.argv[1:] or ["positions"]
    if a[0] == "positions": P, o = positions(); json.dump({str(k): list(v) for k, v in sorted(P.items())}, open(FILE, "w"), indent=0); print("world: %d rooms -> %s; round ways that do not close: %s" % (len(P), FILE, o))
    elif a[0] == "map": picture([int(x) for x in a[1:]] or [int(k) for k in json.load(open(FILE))], os.environ.get("WORLD_OUT", "world_map.png"))
