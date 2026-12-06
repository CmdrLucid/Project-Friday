#!/usr/bin/env python3
"""walkcheck.py ROM [ROOMS] [--min N] [--all]  -- 'WHERE NIGEL CAN WALK, NOTHING MAY STAND FOR THE LIGHT' (user 2026-12-06: find shadow faults like
the phantom bushes / odd sword light / box shadows automatically instead of walking every room with the sword at night).
Part 1 (this file, offline, seconds): every plant light model of data/plants.json (feet + the models' heights from data/proxies/plant_*.obj) against the
game's walkable cells (height map, not blocked; 0000 words inside the room = floor 0, LESSONS 86). A plant whose model reaches more than N (default 20)
units into the space above a walkable floor (the floor .. floor + 40 = where Nigel's body is) under its CORE (+-6 units around the foot) is listed:
  476 (2026-12-06): a false bush row on walkable grass (crown 0..27 over the grass at 16 = 27 units in Nigel's space);
  473 (2026-12-06): bushes standing ON a walkable bush field (foot 32 on the field top 32) instead of the ground below.
A bush inside a walkable bush field whose foot is on the ground below (top - 16) reaches 11 units above the top: that is the drawn crown, not listed.
Part 2 (--dump PREFIX): the light's own geometry after all ops (door niche fills, ground / void ops, fine fields) from a game run with
LANDSTALKER_LT_DUMPWALK=PREFIX (patch_lights, one file per room entered; e.g. through tools/lightedges.py, which passes LANDSTALKER_LT_* on).
Tested cells: by default those near Nigel's real paths (every rec_*.chk in ~/Project-Friday-Test/aufnahmen + docs/replays, cells within 2 of a visited cell at the
same floor): forests drawn on walkable ground beside the paths (425: one step above the path) are never entered. --all: every walkable cell reachable from
the room's exits / entities (many forest false alarms).  Local test aid: reads the ROM and the recordings, writes nothing."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import romroom

BODY = 40          # Nigel's body above the floor (world units)
CORE = 6           # the part of a model around its foot that is tested (the crown's middle; its rim may hang over a path)

def model_tops():
    out = {}
    for name in ("pine", "small", "bush", "bigtree"):
        p = os.path.join(HERE, "..", "data", "proxies", "plant_%s.obj" % name)
        zs = [float(l.split()[3]) for l in open(p) if l.startswith("v ")] if os.path.isfile(p) else [0.0]
        out[name] = (max(0.0, min(zs)), max(zs))
    return out

def walk_floors(rom, room):
    """{(world cell x, y): floor z} of the walkable cells (height map word not blocked; 0000 inside the room's rectangle = floor 0)"""
    a = romroom.arrays(romroom.decode(rom, room))['HM']
    nz = [(x, y) for (x, y), v in a.items() if v]
    if not nz: return {}
    x0 = min(c[0] for c in nz); x1 = max(c[0] for c in nz); y0 = min(c[1] for c in nz); y1 = max(c[1] for c in nz)
    out = {}
    for (x, y), v in a.items():
        if not (x0 <= x <= x1 and y0 <= y <= y1) or v == 0x4000: continue
        if (v >> 8) & 0x60: continue
        out[(x + 12, y + 12)] = 16 * ((v >> 8) & 15)
    return out

_g = None
def reachable(rom, room, wf):
    """the walkable cells Nigel can REACH: flood fill from the room's exits (map connections, roomgraph.py) and its entities' cells over walkable
    neighbours (up at most 2 height steps = a jump, down any). Forests drawn on walkable cells inside a blocked ring (425) are never reached.
    A room without seeds: every walkable cell counts."""
    global _g
    import roomgraph
    if _g is None: _g = roomgraph.read(rom)
    seeds = []
    for c in _g["conns"]:
        for k in ("1", "2"):
            if c["r" + k] == room: seeds.append((c["x" + k], c["y" + k]))
    for e in _g["entities"].get(room, []): seeds.append((e["x"], e["y"]))
    st = []
    for (x, y) in seeds:
        for q in ((x, y), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in wf: st.append(q)
    if not st: return set(wf)
    seen = set(st)
    while st:
        c = st.pop(); h = wf[c]
        for q in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)):
            if q in wf and q not in seen and wf[q] - h <= 32: seen.add(q); st.append(q)
    return seen

def visited_cells(files):
    """{room: {cells}} where Nigel stood in recordings (.chk lines: frame room X.ss Y.ss ..., every 120 frames)"""
    out = {}
    for fn in files:
        for l in open(fn):
            p = l.split()
            if len(p) < 4 or "." not in p[2]: continue
            try: out.setdefault(int(p[1]), set()).add((int(p[2].split(".")[0]), int(p[3].split(".")[0])))
            except ValueError: pass
    return out

def near_visited(wf, vis, r=2):
    """walkable cells within r cells of a visited cell AT THE SAME FLOOR (spreading up a step would walk into the forests beside a path: 425)"""
    out = set(c for c in vis if c in wf); fr = list(out)
    for _ in range(r):
        nx = []
        for c in fr:
            for q in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)):
                if q in wf and q not in out and wf[q] == wf[c]: out.add(q); nx.append(q)
        fr = nx
    return out

def check(rom, rooms, minin, visited=None):
    pl = json.load(open(os.path.join(HERE, "..", "data", "plants.json")))["rooms"]
    tops = model_tops(); hits = {}
    for room in rooms:
        plants = pl.get(str(room))
        if not plants: continue
        wf = walk_floors(rom, room)
        if visited is not None:   # only where Nigel walks in recordings (+2 cells): forests on walkable ground beside the paths (425) are never entered
            if room not in visited: continue
            keep = near_visited(wf, visited[room], 0)
        else: keep = reachable(rom, room, wf)
        wf = {c: f for c, f in wf.items() if c in keep}
        for name, X, Y, z in plants:
            lo, hi = tops.get(name, (0.0, 30.0))
            best = None
            for cx in range(int((X - CORE) // 16), int((X + CORE) // 16) + 1):
                for cy in range(int((Y - CORE) // 16), int((Y + CORE) // 16) + 1):
                    f = wf.get((cx, cy))
                    if f is None: continue
                    inside = min(z + hi, f + BODY) - max(z + lo, f)
                    if inside > minin and (best is None or inside > best[0]): best = (inside, cx, cy, f)
            if best: hits.setdefault(room, []).append((name, X, Y, z) + best)
    return hits

def check_dump(rom, prefix, visited, minin):
    """part 2: the game's own light geometry per walkable cell (LANDSTALKER_LT_DUMPWALK=prefix files 'x y floor light_top fine_max slab_bottom', patch_lights):
    a walkable cell (near Nigel's paths) whose light top is VOID (= wall) or more than N above the floor, or whose fine geometry rises more than N above
    the floor without a slab gap of BODY over it (a bridge / arch Nigel walks under is fine) = something stands where Nigel walks
    (252 / 263, 2026-12-06: the door niche fill turned floor strips into wall)."""
    import glob, re
    hits = {}
    for fn in glob.glob(prefix + "_*.txt"):
        m = re.search(r"_(\d+)\.txt$", fn)
        if not m: continue
        room = int(m.group(1))
        if visited is not None and room not in visited: continue
        rows = {}
        for l in open(fn):
            p = l.split()
            if len(p) == 6: rows[(int(p[0]), int(p[1]))] = tuple(int(v) for v in p[2:])
        wf = walk_floors(rom, room)   # ALL walkable cells (the spread around the paths walks over them); the dump lists only the differing ones
        keep = near_visited(wf, visited[room], 3) if visited is not None else set(wf)   # 3 cells around the paths at the same floor (252: the false wall strip lay 3 cells from where Nigel stood)
        for c in sorted(keep):
            if c not in rows: continue
            g, t, fm, sb = rows[c]
            why = None
            if t == -32768: why = "light: WALL (void) on walkable floor %d" % g
            elif t - g > minin: why = "light top %d over walkable floor %d" % (t, g)
            elif fm - g > minin and not (sb >= 0 and sb - g >= BODY): why = "fine geometry up to %d over floor %d%s" % (fm, g, (" (slab from %d)" % sb) if sb >= 0 else "")
            if why: hits.setdefault(room, []).append((c, why))
    return hits

def main():
    a = [x for i, x in enumerate(sys.argv) if i > 0 and not x.startswith("--") and sys.argv[i - 1] not in ("--min", "--dump")]
    rom = open(a[0], "rb").read()
    minin = float(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 20.0
    rooms = [int(v) for v in a[1].split(",")] if len(a) > 1 else range(816)
    import glob
    files = [] if "--all" in sys.argv else glob.glob(os.path.expanduser("~/Project-Friday-Test/aufnahmen/*.chk")) + glob.glob(os.path.join(HERE, "..", "docs", "replays", "*.chk"))
    vis = visited_cells(files) if files else None
    if vis is not None: print("walkcheck: cells near Nigel's paths in %d recordings (%d rooms; --all = every reachable walkable cell)" % (len(files), len(vis)))
    if "--dump" in sys.argv:
        pre = sys.argv[sys.argv.index("--dump") + 1]
        dh = check_dump(rom, pre, vis, minin)
        for room, h in sorted(dh.items()):
            print("room %d: %d walked cells with light geometry in Nigel's space" % (room, len(h)))
            for c, why in h: print("   cell %d,%d: %s" % (c[0], c[1], why))
        print("walkcheck --dump: %d cells in %d rooms" % (sum(len(h) for h in dh.values()), len(dh)))
        return
    hits = check(rom, rooms, minin, vis)
    for room, h in sorted(hits.items()):
        print("room %d: %d plants in Nigel's space" % (room, len(h)))
        for name, X, Y, z, inside, cx, cy, f in sorted(h, key=lambda t: (t[2], t[1])):
            print("   %-5s foot %6.1f %6.1f z %4d  walkable cell %d,%d floor %d: %d units into the body" % (name, X, Y, z, cx, cy, f, inside))
    print("walkcheck: %d plants in %d rooms" % (sum(len(h) for h in hits.values()), len(hits)))

if __name__ == "__main__":
    main()
