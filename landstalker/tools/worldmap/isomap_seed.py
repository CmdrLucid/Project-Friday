"""The map of an entrance randomizer seed: the game's own layout with the seed's connections as portals (after
the layout tests I514 - I530: a shuffled seed laid out anew stayed impossible to read whatever was tried; so: the normal map, every exit marked with where it leads, as the trackers of other room
randomizers do; a route through the seed's exits drawn on demand is next).

The game's map (isomap_game.py) is map.bin (every room with its tile pictures) and layout.map (the normal layout: rooms'
places, lines). A seed with entrance_rando 1 pairs every doorway, staircase and warp pad anew (slot_data "entrances": [record,
side, record, side], see src/archipelago/patch_entrances.py). Its map file:

  1. the base map's connections (the export, MAP_DIR/work/rooms.json) with every door / stairs / warp line of a record the
     seed pairs replaced by the seed's pair (each end as the ROM's connection record names it; drops and ladders stay)
  2. layout.map's rooms as they are; each of its lines kept where the seed keeps the ROM's connection (drops, ladders, a pair
     the seed made as in the ROM); every other connection of the seed a portal (mode 4, isomap_draw.c M_PORTAL: no line, a
     ring at each doorway with the id of the room it leads to)
  3. OUT: "TMAL", version, NR, NC, NR rooms (14 ints, as map.bin), NC lines (14 ints, as map.bin), the stacking shifts (count,
     then group t pairs); little endian. A second or so, no layout run.

Since 2026-11-16 (the map files are the same for all types of seeds) the game makes no file per seed: it draws
the game's own layout.map and lays the seed's portals on it itself (src/map/isomap_seedmap.c, the same steps, with the tables of
er_tables below, compiled in by src/map/patch_map.py). This file: those tables, write_layout / read_layout (src/map/isomap_game.py),
and seed_conns / seed_layout as the C step's test reference.

usage: isomap_seed.py ROM MAP_DIR SEED.json OUT.map   (a test: the seed's layout as a file, the lines the game makes)
"""
import json, os, struct, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = {"door": 0, "stairs": 1, "drop": 2, "ladder": 3, "warp": 4}
M_PORTAL = 4


def data_file(name):
    p = os.path.join(HERE, name)
    return p if os.path.isfile(p) else os.path.join(HERE, "..", "..", "data", name)


def read_recs(rom):
    """every connection record of the ROM (RoomExitsPtr $0A0A08 -> 8 bytes each: word room 1 | bits, x1, y1, word room 2, x2, y2)
    -> {address: [[room1, x1, y1], [room2, x2, y2]]}, a variant room as its original (data/map_rooms.json variant_of: the map has
    only the originals)"""
    b = open(rom, "rb").read()
    var = {r["id"]: r["variant_of"] for r in json.load(open(data_file("map_rooms.json"), encoding="utf-8"))["rooms"] if "variant_of" in r}
    a = struct.unpack(">I", b[0x0A0A08:0x0A0A0C])[0]
    out = {}
    while a + 8 <= len(b):
        w1, x1, y1, w2, x2, y2 = struct.unpack(">HBBHBB", b[a:a + 8])
        if w1 == 0xFFFF or w1 & 0x8000:
            break
        r1, r2 = w1 & 0x3FF, w2 & 0x3FF
        out[a] = [[var.get(r1, r1), x1, y1], [var.get(r2, r2), x2, y2]]
        a += 8
    return out


def rc_(c, e):   # an end's ROM cell: isomap_export moves an end to data/ap_locks.json exit_marks' cell for the layout and keeps
    # the ROM's as "oa" / "ob" (51's hole); the seed's records and falls name the ROM's
    return c.get("o" + e, c[e])


def er_tables(base, recs):
    """the tables the game needs to lay out a seed's map itself (the map files are the same for all types
    of seeds: no map file per seed, the game's layout.map with the seed's portals made in the game, src/map/isomap_seedmap.c; the
    same steps as seed_conns / seed_layout, which stay as the test reference) -> (base, recs, fends):
      base:  every line of the base map (MAP_DIR/work/rooms.json conns): [room a, x, y, room b, x, y, kind, oneway]
      recs:  every connection record of the ROM, sorted: [record, the base line it is (-1 none), room, x, y (side 0), room, x, y
             (side 1)] (a twin record one tile apart: the base map's one line)
      fends: each hole / elevator / ladder / scripted warp line's two ends: [room, x, y, 0 top / 1 bottom, its base line, kind,
             one way (a drop or a scripted warp)]"""
    near = lambda p, q: p[0] == q[0] and abs(p[1] - q[1]) <= 1 and abs(p[2] - q[2]) <= 1
    conns = base["conns"]
    er = [k for k, c in enumerate(conns) if c["kind"] in ("door", "stairs", "warp") and not c.get("oneway")]
    B = [[c["a"][0], c["a"][1], c["a"][2], c["b"][0], c["b"][1], c["b"][2], KIND[c["kind"]], int(bool(c.get("oneway")))] for c in conns]
    RC = []
    for rec in sorted(recs, key=int):
        ends = recs[rec]
        hit = -1
        for exact in (True, False):
            for k in er:
                c = conns[k]
                if any((rc_(c, ea) == ends[0] and rc_(c, eb) == ends[1]) if exact else (near(rc_(c, ea), ends[0]) and near(rc_(c, eb), ends[1]))
                       for ea, eb in (("a", "b"), ("b", "a"))):
                    hit = k
                    break
            if hit >= 0:
                break
        ends = [list(e) for e in ends]
        if hit >= 0:   # (an end moved by data/ap_locks.json exit_marks: the portal at the drawn cell, as the base line;
            # 192's exit to 196 at 22,32 instead of the ROM's 22,31, on the map and minimap with a seed too)
            c = conns[hit]
            for i in (0, 1):
                for e in ("a", "b"):
                    if "o" + e in c and list(rc_(c, e)) == ends[i]:
                        ends[i] = list(c[e])
        RC.append([int(rec), hit] + ends[0] + ends[1])
    FE = []
    for k, c in enumerate(conns):
        if c["kind"] in ("drop", "ladder") or c.get("oneway"):
            top, bot = ("a", "b") if c["ua"] < 0 else ("b", "a")
            ow = int(c["kind"] == "drop" or bool(c.get("oneway")))
            FE.append(list(rc_(c, top)) + [0, k, KIND[c["kind"]], ow])
            FE.append(list(rc_(c, bot)) + [1, k, KIND[c["kind"]], ow])
    return B, RC, FE


def seed_conns(base, recs, pairs, log=print, falls=()):
    """the base map's lines with every door / stairs / warp line of a record the seed pairs replaced by the seed's lines, and
    every hole / elevator / ladder line by the seed's falls (slot_data "falls", each way by itself) -> conns"""
    near = lambda p, q: p[0] == q[0] and abs(p[1] - q[1]) <= 1 and abs(p[2] - q[2]) <= 1
    conns = base["conns"]
    er = [k for k, c in enumerate(conns) if c["kind"] in ("door", "stairs", "warp") and not c.get("oneway")]   # (oneway: a scripted warp, a fall below)
    used = {r for p in pairs for r in (p[0], p[2])}
    info, taken = {}, set()   # ((rec, side) -> (kind, s, u)), base lines replaced
    for rec in sorted(used):
        ends = recs.get(str(rec))
        if not ends:
            log("isomap_seed: record $%06X is not in the ROM's table" % rec)
            continue
        hit = None
        for exact in (True, False):   # (by both ends; else a twin record one tile apart: the base map has one line for the two)
            for k in er:
                c = conns[k]
                for o, (ea, eb) in enumerate((("a", "b"), ("b", "a"))):
                    if (rc_(c, ea) == ends[0] and rc_(c, eb) == ends[1]) if exact else (near(rc_(c, ea), ends[0]) and near(rc_(c, eb), ends[1])):
                        hit = (k, ea, eb)
                        break
                if hit:
                    break
            if hit:
                break
        if not hit:
            log("isomap_seed: record $%06X (%s - %s) has no line on the base map" % (rec, ends[0], ends[1]))
            continue
        k, ea, eb = hit
        c = conns[k]
        taken.add(k)
        info[(rec, 0)] = (c["kind"], c["s" + ea], c["u" + ea])
        info[(rec, 1)] = (c["kind"], c["s" + eb], c["u" + eb])
    # holes, elevators, ladders: [room, x, y, room, x, y, how, ...], how 0 = from a top end (a hole) to a bottom end (a landing),
    # 1 = climbing from a bottom end to a top end; the base map's line of each: its top end goes down (u -1)
    fend, flines, fseen = {}, [], set()
    for k, c in enumerate(conns if falls else ()):
        if c["kind"] in ("drop", "ladder") or c.get("oneway"):   # (oneway: data/ap_locks.json script_warps, a warp line a to b; the seed's
            # "falls" have it as a hole: 781 -> 475)
            top, bot = ("a", "b") if c["ua"] < 0 else ("b", "a")
            fend[(tuple(rc_(c, top)), 0)] = (k, c["kind"], c["s" + top], c["u" + top], int(c["kind"] == "drop" or bool(c.get("oneway"))))
            fend[(tuple(rc_(c, bot)), 1)] = (k, c["kind"], c["s" + bot], c["u" + bot], int(c["kind"] == "drop" or bool(c.get("oneway"))))
    # (each end's ring where the seed uses it: where one leaves through it (a hole's real cell, a ladder's / elevator's climb
    # cell), else where one lands; 726's well: its ROM cell is in the source of
    # its tile swap, walled in off the room)
    at = {}
    for f in falls:
        at[(tuple(f[0:3]), int(f[6] == 1))] = [f[0], f[7], f[8]]
    for f in falls:
        at.setdefault((tuple(f[3:6]), int(f[6] == 0)), [f[3], f[9], f[10]])
    for f in falls:
        ea, eb = (tuple(f[0:3]), int(f[6] == 1)), (tuple(f[3:6]), int(f[6] == 0))
        if ea not in fend or eb not in fend:
            log("isomap_seed: fall %s has no line on the base map" % (f[:7],))
            continue
        if frozenset((ea, eb)) in fseen:
            continue
        fseen.add(frozenset((ea, eb)))
        (ka, kind, s1, u1, ow), (kb, _, s2, u2, _o) = fend[ea], fend[eb]
        taken |= {ka, kb}
        flines.append(dict(a=at.get(ea, list(ea[0])), b=at.get(eb, list(eb[0])), kind=kind, sa=s1, sb=s2, ua=u1, ub=u2, orig=int(ka == kb),
                           oneway=int(ow and f[6] == 0)))
    if falls:
        log("isomap_seed: hole / elevator / ladder lines replaced by %d of the seed's ways (%d as in the ROM)" % (len(flines), sum(c["orig"] for c in flines)))
    out = [dict(c, orig=1) for k, c in enumerate(conns) if k not in taken] + flines
    rom_pairs = {frozenset((tuple(v[0]), tuple(v[1]))) for v in recs.values()}   # (a seed pair the ROM has too: its line stays)
    seen = set()
    for ra, sa, rb, sb in pairs:
        key = frozenset([(ra, sa), (rb, sb)])
        if key in seen or (ra, sa) not in info or (rb, sb) not in info:
            continue
        seen.add(key)
        ka, s1, u1 = info[(ra, sa)]
        kb, s2, u2 = info[(rb, sb)]
        out.append(dict(a=recs[str(ra)][sa], b=recs[str(rb)][sb], kind=ka if ka == kb else "warp", sa=s1, sb=s2, ua=u1, ub=u2,
                        orig=int(frozenset((tuple(recs[str(ra)][sa]), tuple(recs[str(rb)][sb]))) in rom_pairs)))
    log("isomap_seed: %d of %d lines replaced by %d of the seed's pairs" % (len(taken), len(conns), len(seen)))
    return out


def write_layout(scene, out, base=None):
    """layout.scene.txt -> the layout file (see the top); the tiles are left out (the same in every layout: map.bin's).
    base: the scene map.bin was packed from (src/map/isomap_game.py: the whole map): this scene is one map of map_parts.py (the
    overworld, a dungeon, a town): every room of map.bin is written
    (its tiles' place in map.bin: nt, t0 of base), this scene's rooms where this scene has them, the others as base has them and
    left off the map (the "on" list: this scene's rooms; isomap_draw.c imap_on)"""
    R, C, J, G, Z, P = [], [], {}, [], [], []
    with open(scene) as f:
        for l in f:
            t = l[0]
            if t == "P":   # (a room drawn above the others of its floor: map_parts.py layers, isomap_draw.c room_layer)
                q = l.split()
                if len(q) >= 3:
                    P.append([int(q[1]), int(q[2])])
            elif t == "R":
                R.append([int(v) for v in l.split()[1:15]])
            elif t == "C":
                C.append([int(v) for v in l.split()[1:12]])
            elif t == "J":
                k, m2, row = (int(v) for v in l.split()[1:4])
                J[k] = (m2, row)
            elif t == "G":
                G.append([int(v) for v in l.split()[1:3]])
            elif t == "Z":   # (a cell's height by hand: data/ap_locks.json exit_marks [x, y, z], isomap_export.py zfix)
                Z.append([int(v) for v in l.split()[1:5]])
    on = []
    if base:
        mine = {r[0]: r for r in R}
        R2 = []
        for l in open(base):
            if l[0] == "R":
                b = [int(v) for v in l.split()[1:15]]
                r = mine.get(b[0])
                if r:
                    r = list(r)
                    r[10], r[11] = b[10], b[11]
                    on.append(b[0])
                R2.append(r or b)
        R = R2
    save_layout(out, R, [c + [1 if k in J else 0] + list(J.get(k, (0, 0))) for k, c in enumerate(C)], G, Z, P, on)


def save_layout(out, R, C, G, Z=(), P=(), on=()):
    """rooms, lines (14 ints each), stacking shifts, cells' heights by hand (room x y z), rooms drawn above (room layer), the rooms on
    this map (none: all) -> the layout file (temp file + rename)"""
    tmp = out + ".tmp"
    with open(tmp, "wb") as f:
        f.write(b"TMAL" + struct.pack("<4i", 1, len(R), len(C), 0))
        for r in R:
            f.write(struct.pack("<14i", *r))
        for c in C:
            f.write(struct.pack("<14i", *c))
        f.write(struct.pack("<i", len(G)))
        for g in G:
            f.write(struct.pack("<2i", *g))
        f.write(struct.pack("<i", len(Z)))
        for z in Z:
            f.write(struct.pack("<4i", *z))
        f.write(struct.pack("<i", len(P)))
        for q in P:
            f.write(struct.pack("<2i", *q))
        f.write(struct.pack("<i", len(on)))
        for r in on:
            f.write(struct.pack("<i", r))
    os.replace(tmp, out)


def read_layout(path):
    """a layout file -> (rooms, lines, stacking shifts)"""
    d = open(path, "rb").read()
    if d[:4] != b"TMAL":
        sys.exit("isomap_seed: %s is no layout file" % path)
    _, nr, nc, _ = struct.unpack("<4i", d[4:20])
    o = 20
    R = [list(struct.unpack("<14i", d[o + i * 56:o + i * 56 + 56])) for i in range(nr)]
    o += nr * 56
    C = [list(struct.unpack("<14i", d[o + i * 56:o + i * 56 + 56])) for i in range(nc)]
    o += nc * 56
    ng = struct.unpack("<i", d[o:o + 4])[0]
    G = [list(struct.unpack("<2i", d[o + 4 + i * 8:o + 12 + i * 8])) for i in range(ng)]
    o += 4 + ng * 8
    nz = struct.unpack("<i", d[o:o + 4])[0] if len(d) >= o + 4 else 0
    read_layout.Z = [list(struct.unpack("<4i", d[o + 4 + i * 16:o + 20 + i * 16])) for i in range(nz)]
    return R, C, G


def seed_layout(R, C, conns):
    """the normal layout's rooms and lines, the seed's connections (seed_conns) -> its lines: a normal line kept where the seed
    keeps the ROM's connection (drops, ladders, a pair the seed made as in the ROM; not two rooms joined by other doorways:
    410 - 172 kept as a warp line), every other seed connection a portal"""
    pair = lambda a, b: (min(a, b), max(a, b))
    joined = {pair(c["a"][0], c["b"][0]) for c in conns if c.get("orig")}
    keep = [c for c in C if c[3] == c[6] or pair(c[3], c[6]) in joined]
    kept = {pair(c[3], c[6]) for c in keep}
    portals = [[KIND[c["kind"]], M_PORTAL, -1, c["a"][0], c["a"][1], c["a"][2], c["b"][0], c["b"][1], c["b"][2],
                1 if c["kind"] == "drop" and not c.get("twoway") or c.get("oneway") else 0, 0, 0, 0, 0]
               for c in conns if c["a"][0] != c["b"][0] and not (c.get("orig") and pair(c["a"][0], c["b"][0]) in kept)]
    return keep + portals


def make(rom, map_dir, seed, out):
    t0 = time.time()
    work = os.path.join(map_dir, "work")
    sd = json.load(open(seed, encoding="utf-8")).get("slot_data", {})
    pairs, falls = sd.get("entrances") or [], sd.get("falls") or []
    if not pairs:
        sys.exit("isomap_seed: %s has no entrances (entrance_rando 0): the game's own map" % seed)
    base = json.load(open(os.path.join(work, "rooms.json")))
    recs = {str(k): v for k, v in read_recs(rom).items()}
    conns = seed_conns(base, recs, pairs, falls=falls)
    R, C, G = read_layout(os.path.join(map_dir, "layout.map"))
    lines = seed_layout(R, C, conns)
    save_layout(out, R, lines, G, read_layout.Z)
    print("isomap_seed: %s: %d lines kept, %d portals, %d KB in %.1f s" % (out, sum(1 for c in lines if c[1] != M_PORTAL),
          sum(1 for c in lines if c[1] == M_PORTAL), os.path.getsize(out) // 1024, time.time() - t0), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 4:
        make(*a)
    else:
        sys.exit(__doc__)
