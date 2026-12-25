#!/usr/bin/env python3
"""find_barred.py [ROOM ...] [--map | --fix] : ground of the outdoor rooms that looks free but is shut in the height map (user 2026-12-24: 'es gibt immer wieder mal Grundflaeche, auf der man nicht gehen kann').
A cell counts when it is blocked, lawn / path / sand is drawn there at the height of a free neighbour, and nothing (plant, house, fence, thing) stands on it.  Groups: [size, touches the rim of the map]."""
import glob, json, math, os, re, struct, sys
R = os.path.join((os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")), "rooms/")
BOX = {}
def box(f):                                               # half sizes of a model on the ground: its accessors' limits (places of nodes are small and left out)
    if f not in BOX:
        A = (os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")) + "/"; p = next((q for q in (A + f, A + "game/near/" + f) if os.path.exists(q)), None); BOX[f] = (-9, 9, -9, 9)
        if p:
            h = open(p, "rb").read(1 << 21); n = struct.unpack("<I", h[12:16])[0]; j = json.loads(h[20:20 + n]) if 20 + n <= len(h) else json.loads(open(p, "rb").read()[20:20 + n]); L = []
            for q in j.get("nodes", []):
                if "mesh" not in q: continue
                t = q.get("translation", (0, 0, 0))
                for m in j["meshes"][q["mesh"]]["primitives"]: c = j["accessors"][m["attributes"]["POSITION"]]; L.append((c["min"][0] + t[0], c["max"][0] + t[0], c["min"][2] + t[2], c["max"][2] + t[2]))
            if L: BOX[f] = (min(q[0] for q in L), max(q[1] for q in L), min(q[2] for q in L), max(q[3] for q in L))
    return BOX[f]
def on(i, x, y, more=5.0):                                # the place lies on or right beside this thing
    b = box(i[0]); a = math.radians(i[4]); k = i[5] if len(i) > 5 else 1; dx, dy = x - i[1], y - i[2]; u, v = (dx * math.cos(a) - dy * math.sin(a)) / k, (dx * math.sin(a) + dy * math.cos(a)) / k
    return b[0] - more < u < b[1] + more and b[2] - more < v < b[3] + more
def look(n):
    d = json.load(open(R + "out%d.json" % n)); f = R + "room%d_cells.json" % n
    if not os.path.exists(f): return None
    C = {(c[0], c[1]): (c[2], c[3]) for c in json.load(open(f))["cells"]}; G = {(g[0], g[1]): (g[2], g[3]) for g in d["ground"]}
    for k in d.get("soft", []) + d.get("extra_cells", []): C[(k[0], k[1])] = (k[2], 0)
    I = d["items"]; bad = set()
    N = lambda k: [(k[0] + a, k[1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    free = {k for k, v in C.items() if not v[1]}; show = {k for k, v in G.items() if v[0] in "gds" or v[0] == "p"}
    todo = [q for k in free for q in N(k) if q in C and q not in free]; seen = set()
    while todo:
        k = todo.pop()
        if k in seen: continue
        seen.add(k)
        if k not in show or not C[k][1]: continue
        near = [q for q in N(k) if q in free or q in bad]
        if not any(G.get(q, ("", -9))[1] == G[k][1] for q in near): continue
        x, y = 16 * k[0] + 8, 16 * k[1] + 8
        if any(on(i, x, y) for i in I): continue
        bad.add(k); todo += [q for q in N(k) if q in C and q not in free and q not in bad]; seen -= {q for q in N(k) if q not in bad}
    groups = []; left = set(bad)
    while left:
        g = [left.pop()]
        for k in g:
            for q in N(k):
                if q in left: left.discard(q); g.append(q)
        groups.append(g)
    return d, C, G, bad, sorted(groups, key=len, reverse=True)
LEAVE = {449, 148}                                        # the boulders of the landslide are things of the story; the ledge of the start
def fix(n):
    """opens what lies inside, plants a bush where the map ends (else he walks off its rim); returns what it did"""
    r = look(n)
    if not r or n in LEAVE or not r[3]: return 0, 0
    d, C, G, bad, _ = r; out = [k for k in sorted(bad) if any((k[0] + a, k[1] + b) not in C for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for k in out: d["items"].append(["massan_square/Shrub.glb", 16 * k[0] + 8, 16 * k[1] + 8, 16 * G[k][1], 90 * ((k[0] + 2 * k[1]) % 4), 1])
    d["soft"] = d.get("soft", []) + [[k[0], k[1], G[k][1]] for k in sorted(bad) if k not in out]
    json.dump(d, open(R + "out%d.json" % n, "w")); return len(bad) - len(out), len(out)
if __name__ == "__main__":
    a = sys.argv[1:]; show = "--map" in a; a = [int(x) for x in a if x.isdigit()] or sorted(int(re.search(r"out(\d+)", f)[1]) for f in glob.glob(R + "out*.json"))
    for n in a:
        if "--fix" in sys.argv: print(n, "opened %d, bushes %d" % fix(n)) if look(n) and look(n)[3] else None; continue
        r = look(n)
        if not r or not r[4]: continue
        d, C, G, bad, groups = r; print(n, "barred", len(bad), "groups", [(len(g), min(g)) for g in groups][:12])
        if show:
            xs = [k[0] for k in C]; ys = [k[1] for k in C]
            for y in range(min(ys), max(ys) + 1): print("%2d " % y + "".join("!" if (x, y) in bad else " " if (x, y) not in C else "." if not C[(x, y)][1] else "#" for x in range(min(xs), max(xs) + 1)))
