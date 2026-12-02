#!/usr/bin/env python3
"""Rooms, doors and connections from the ROM (read at build time; nothing from the ROM is kept in the code or the repo).

rom_rooms(path) reads the room table, connection records, stairs, drops, height maps and doors, and cleans the records
(every room and connection of the ROM, none left out by hand; warps from the ROM, is_warp). It returns
(out, orig): out[room] = the room's shape (x0, y0, doors, ..., floor) or None; orig: variant room -> original room. What it
worked out is also left in ROM_EXTRA (conns, side, updown, fall_ud, region, get_hm, warps, rom, romrender, floor_of, ...)
for src/map/isomap_export.py. Floors: the saved ones in data/map_rooms.json, or, with FLOOR_FIND set (by
src/map/generate_floor_value.py), worked out by that hook.
Uses Project-Friday's landstalker/tools (romroom, romrender, ...), found from here.
Not a build patch (no patch_ prefix: src/run_friday.py does not stage it)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TILES = 2   # game tiles per map cell, both ways (smaller cells that stand for a fixed piece of the game's map;
            # 2 since the cells are drawn 8 x 4 px)
NEAR = max(1, 4 // TILES)   # doors up to this many cells apart are next to each other (4 tiles; the side
                           # rule for doors next to each other stopped working when the cells became 2 tiles)
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))   # C side index: 0 +X (SE edge), 1 -X (NW), 2 +Y (SW), 3 -Y (NE); step in game X, Y
DOOR_SIDE = {1: 3, 2: 0, 3: 2, 4: 1}        # door floor types 01 NE, 02 SE, 03 SW, 04 NW = the way one walks through them
STAIRS = 5                                  # floor type 05: stairs
TURN_BIT, TURN_SHIFT = 16, 5                # door edge byte: the door goes some cells (bits 5..6: by that side) before its side
PLAIN_DOOR = 6                              # floor type 06: a door without a way (the other end of its connection has one)
CONN_SIDE = ((0x02, 3), (0x04, 1), (0x08, 3), (0x10, 1))   # connection record bits: room 1's way out NE / NW (doors), NE / NW (stairs)
STAIRS_SIDES = {-1: (0, 2), 1: (1, 3)}
LADDER_STAIRS = True   # a drop down a hole with a ladder: a connection like stairs, not a drop
LADDER_REC = 0xA1A9    # (the record address such a connection gets instead of FALL_TABLE)
FALL_TABLE = 0xA1A8   # the game's fall destinations (LoadRoomFallClimbDestinations $00A114): words room, room below; ends < 0
LADDER_SIDE = {0x0B: 1, 0x0C: 3}   # floor types 0B ladder NW, 0C ladder NE: the way up it (e.g. 803 - 804 - 805
                                   # joined by a ladder); not 0F (elevators, also
                                   # the pad one lands on): no way (an elevator gives no direction)
DROP_CHAIN_WAY = False  # a chain of drops (a room one falls into, another out of) all one way; off (the chains
                        # rule removed)
DROP_ANY_WAY = True    # a drop whose way the game does not give: guessed out of all four ways, not only S / W out of the room above)
DROP_SW_PREF = 3       # a guessed drop: the ways other than S / W out of the room above count this many room tiles more
ROM_EXTRA = {}   # (rom_rooms: its records and ways, for src/map/isomap_export.py)
FLOOR_FIND = None     # src/map/generate_floor_value.py sets this to its floor rules (rom_rooms); None: the saved floors
HOLE = 7              # floor type 07: a hole, Nigel falls through to the room below       # stairs down lead S / W on the map, up N / E
# Warps (no hand-kept file of shortcuts: every real warp of the game marked as a warp): a
# connection record (not a drop or a ladder) with an end on a warp pad (floor type 08, blocked or not: the tree rooms 510 - 539,
# 764 - 777, 575 - 591, ...) or on floor type 09 (751 -> 754), or with both ends on plain floor (no door, stairs or pad: the
# KN Cave warps 171 -> 637, 172 -> 404 / 410, checked in game). Not a way the map shows: no line, no layout pull, a brown square
# at each end with the room it leads to; no floor relation. Before: data/shortcuts.json (room pairs) and the warp rooms by id.
WARP_PAD = 0x08
WARP_FLOOR = 0x09


def is_warp(c, get_hm):
    """connection record c a warp (see above)"""
    if c["addr"] in (FALL_TABLE, LADDER_REC):
        return False
    t1 = ((get_hm(c["r1"]) or {}).get((c["x1"], c["y1"])) or 0) & 0x3F
    t2 = ((get_hm(c["r2"]) or {}).get((c["x2"], c["y2"])) or 0) & 0x3F
    return WARP_PAD in (t1, t2) or WARP_FLOOR in (t1, t2) or (t1 == 0 and t2 == 0)


def room_swaps(rom, rooms):
    """the tile swaps the map draws a room with (e.g. 244 and 243 as after Verla Mine, their tile-swap
    version): RoomGfxSwapFlags $004FEA (read by CheckTileSwapFlags $004DFC: word room, byte flag
    byte ($FF: always), byte flag bit | swap number << 3); the always ones as the game always loads them (637, 533, 155, 244), the
    flagged ones only for a room with "drawn_swapped": true in data/map_rooms.json (243: MARLEY_KILLED, FF1028.0). Each swap number
    n -> its TileSwaps $00512C entry (LoadTileSwap $004EC6: 16 bytes, word room at +$C, byte n - 1 at +$E) -> {room: [entry bytes]}"""
    w = lambda a: rom[a] << 8 | rom[a + 1]
    out, a = {}, 0x4FEA
    while not w(a) & 0x8000:
        room, fb, nb = w(a), rom[a + 2], rom[a + 3]
        if fb == 0xFF or rooms.get(room, {}).get("drawn_swapped"):
            e = 0x512C
            while not w(e + 12) & 0x8000:
                if w(e + 12) == room and rom[e + 14] == (nb >> 3) - 1:
                    out.setdefault(room, []).append(rom[e:e + 16])
                    break
                e += 16
        a += 4
    return out


def apply_swap(arr, e):
    """one TileSwaps entry on a room's arrays (romroom.arrays: FG / BG by RAM cell, HM by height-map cell = RAM cell - 12), as
    DoMapTileSwap $004EF4 / SwapHMTiles $004F8C copy them, cell by cell in the game's order: +0 source x, y, +2 target x, y, +4 width - 1,
    height - 1 (the picture's blocks), +6 / +8 / +10 the same for the height map (a rectangle); +15 the blocks' copy: 0 a rectangle,
    1 rows stepping one cell +X each (FG one cell further +X), 2 columns along +Y stepping one cell +X each (BG one cell further +Y)"""
    sx, sy, dx, dy, cw, ch = (e[i] - 256 if e[i] > 127 else e[i] for i in range(6))
    mode = e[15]
    for r in range(ch + 1):
        for c in range(cw + 1):
            for name, ox, oy in (("FG", 1 if mode == 1 else 0, 0), ("BG", 0, 1 if mode == 2 else 0)):
                if mode == 0:
                    u, v = c, r
                elif mode == 1:
                    u, v = c + r + ox, r
                else:
                    u, v = r, r + c + oy
                src = arr[name].get((sx + u, sy + v))
                if src is not None:
                    arr[name][(dx + u, dy + v)] = src
                else:
                    arr[name].pop((dx + u, dy + v), None)
    sx, sy, dx, dy, cw, ch = e[6], e[7], e[8], e[9], e[10], e[11]
    for r in range(ch + 1):
        for c in range(cw + 1):
            arr["HM"][(dx + c - 12, dy + r - 12)] = arr["HM"].get((sx + c - 12, sy + r - 12), 0)


def load_rooms():
    """room id -> room object from map_rooms.json: next to this file in the staged tools/, or in the repo's data/
    when run from src/map."""
    for f in (os.path.join(HERE, "map_rooms.json"), os.path.join(HERE, "..", "..", "data", "map_rooms.json")):
        if os.path.isfile(f):
            return {r["id"]: r for r in json.load(open(f, encoding="utf-8"))["rooms"]}
    sys.exit("rom_rooms.py: map_rooms.json not found (data/map_rooms.json, staged into tools/ by src/run_friday.py)")


def rom_rooms(path):
    """Room shapes and doors from the ROM (read at build time; Project-Friday docs/FORMATS.md, its
    tools/roomgraph.py and tools/romroom.py, staged next to this patch):
     * map connections $11CEA2: one record per door pair (room, cell x, y in each room); each end is a door of its room;
     * the room's height map (hm_w x hm_h cells at cell 12, 12): bit $4000 = blocked, low 6 bits = floor type;
     * room variants $00A3D8: the variant room uses the original room's doors (the map tracks the original).
    All records go through one cleaning step first (records(), so no odd cases
    slip through); each record it leaves out or changes is printed at build time with the reason.
    The room = the free cells connected (4 neighbours, heights ignored) to its doors; its box is cut into cells of
    TILES x TILES tiles; a cell is part of the room when 2 of its tiles are (or a door is in it). A door's direction:
    the door types 01..04, else the connection record's bits (CONN_SIDE), the two ends of a connection always opposite;
    warp pads with no way at either end: the opposite pair with the fewest room tiles beyond both ends. A door is on the room's EDGE when the room ends within 2 tiles past it
    that way (a house door: the walkable tile in the wall) and does not come back further on; the others are inside
    (their line runs through the room to its edge). A door whose way out runs over another door or comes back into
    its room goes 1 cell its way first, then turns to the nearest clean edge (see below).
    -> {room: dict(x0, y0, w, h, mask, doors=[(cx, cy, side, edge, to, up)])}, {variant: original} (up: +1 / -1 stairs up /
    down through the door, 0 not stairs)"""
    for d in (HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "Project-Friday", "landstalker", "tools")):   # Project-Friday: our tools/ is the parent folder
        if os.path.isfile(os.path.join(d, "romroom.py")):
            sys.path.insert(0, d)
            break
    sys.dont_write_bytecode = True
    import roomgraph, romroom, romrender, romgfx
    rom = open(path, "rb").read()
    # (rooms share tilesets and block sets: each unpacked once, by its ROM address; ~18 s -> a few s for all rooms)
    for name in ("lz77", "bigtiles"):
        def cached(rom_, a0, *more, f=getattr(romgfx, name), memo={}):
            if (a0,) + more not in memo:
                memo[(a0,) + more] = f(rom_, a0, *more)
            return memo[(a0,) + more]
        setattr(romgfx, name, cached)
    # (and each room's map decoded once: the height map and the picture use the same)
    def decode_once(rom_, room, f=romroom.decode, memo={}):
        if room not in memo:
            memo[room] = dict(f(rom_, room), room=room)
        return memo[room]
    swaps = room_swaps(rom, load_rooms())

    def arrays_once(r, f=romroom.arrays, memo={}):
        k = (r["ptr"], r.get("room"))   # (rooms sharing one map, 243 / 244, may differ by their swaps)
        if k not in memo:
            memo[k] = f(r)
            for e in swaps.get(r.get("room"), []):
                apply_swap(memo[k], e)
        return memo[k]
    romroom.decode, romroom.arrays = decode_once, arrays_once
    g = roomgraph.read(rom)
    hms = {}

    def get_hm(room):   # the room's height map by RAM cell (x + 12, y + 12); None = not readable
        if room not in hms:
            try:
                r = romroom.decode(rom, room)
                a = romroom.arrays(r)["HM"]
                hms[room] = {(x + 12, y + 12): a[(x, y)] for x in range(r["hm_w"]) for y in range(r["hm_h"])}
            except Exception:
                hms[room] = None
        return hms[room]

    def note(t):   # (an odd record, printed at build time)
        print("rom_rooms.py: ROM: " + t)

    # Variants: the room each one stands for on the map is its first original, followed down the chain (51 -> 52 -> 53:
    # 53 is 51). Rooms that are each other's variant (660 <-> 661) are both real rooms, neither stands for the other
    vof = {}
    for v in g["variants"]:
        vof.setdefault(v["variant"], [])
        if v["room"] not in vof[v["variant"]]:
            vof[v["variant"]].append(v["room"])

    def root(r):
        seen = [r]
        while r in vof:
            nxt = [o for o in vof[r] if o not in seen]
            if len(nxt) < len(vof[r]):   # (back to a room on the way: a loop)
                return seen[0]
            r = min(nxt, key=lambda o: (o in vof, o))   # (an original that is no variant itself first)
            seen.append(r)
        return r
    orig = {v: root(v) for v in vof if root(v) != v}
    for v in sorted(vof):
        if v not in orig:
            note("room %d and its original %s are each other's variant: both stay rooms" % (v, vof[v]))

    def on_floor(room, x, y):   # the record's end tile is in the room's height map (blocked tiles count: warp pads)
        hm = get_hm(room)
        return hm is not None and (x, y) in hm

    # The connection records: each end on its room's floor, variants as their original, no room to itself, each pair of
    # ends once (the ROM lists most both ways). No room or connection is left out by hand (no room
    # is excluded from the map)
    conns, seen = [], set()
    for c in g["conns"]:
        bad = [me for me in (1, 2) if not on_floor(c["r%d" % me], c["x%d" % me], c["y%d" % me])]
        if bad:
            note("record $%X %d (%d,%d) - %d (%d,%d) left out: %s off its room's floor" % (c["addr"], c["r1"], c["x1"], c["y1"], c["r2"], c["x2"], c["y2"],
                 " and ".join("room %d's end" % c["r%d" % me] for me in bad)))
            continue
        c = dict(c, r1=orig.get(c["r1"], c["r1"]), r2=orig.get(c["r2"], c["r2"]))
        if c["r1"] == c["r2"]:
            note("record $%X room %d (%d,%d) - (%d,%d) left out: a room to itself" % (c["addr"], c["r1"], c["x1"], c["y1"], c["x2"], c["y2"]))
            continue
        k = frozenset(((c["r1"], c["x1"], c["y1"]), (c["r2"], c["x2"], c["y2"])))
        if k in seen:
            continue
        seen.add(k)
        conns.append(c)
    for c0 in g["conns"]:
        for me in (1, 2):
            if c0["r%d" % me] in orig and on_floor(c0["r1"], c0["x1"], c0["y1"]) and on_floor(c0["r2"], c0["x2"], c0["y2"]):
                note("record $%X: variant %d's door (%d,%d) to %d is on its original %d%s" % (c0["addr"], c0["r%d" % me], c0["x%d" % me], c0["y%d" % me],
                     c0["r%d" % (3 - me)], orig[c0["r%d" % me]], "" if on_floor(orig[c0["r%d" % me]], c0["x%d" % me], c0["y%d" % me]) else " (off the original's floor)"))

    # Drops (one can drop down floors, the first in 804): the game's fall table, each room's way down to
    # the room below (one per room; the climbs back up are the same pairs). One connection per hole (floor type 07 tiles
    # touching, also corner to corner): its tile nearest its middle, and the same tile in the room below (one lands where
    # one fell; the rooms share their tiles), else the free tile nearest it. Rooms without a hole tile (192, 219: one
    # falls off an edge) have none yet. Each counts as stairs down (FALL_UPDOWN: S / W out of the room above). Variants as
    # their original, each pair of rooms once (e.g. 752 and its variant 753 both fell to 750, two lines from
    # one hole): the entry of the original rooms first, a variant's only when the original has no hole tile.
    # The hole's tile (e.g. 23's hole was picked over 6's door to 5, though the hole has several tiles): one
    # whose spot below is free and no door tile first, then the one nearest the hole's middle. (Not further from the
    # doors: in rooms stacked by stairs such a spot lay in the way of another door's line through the room)
    def clear(room, t):   # tile t of the room no door tile
        v = (get_hm(room) or {}).get(t, 0)
        return (v & 0x3F) not in DOOR_SIDE and (v & 0x3F) != PLAIN_DOOR
    falls = []
    k = FALL_TABLE
    while rom[k] < 0x80:
        falls.append((rom[k] << 8 | rom[k + 1], rom[k + 2] << 8 | rom[k + 3]))
        k += 4
    fall_ud, done, ladder_side, ladder_pair, off_way, ladder_own, ladder_ud = {}, set(), {}, {}, {}, set(), {}
    for up0, lo0 in sorted(falls, key=lambda f: (f[0] in orig or f[1] in orig, falls.index(f))):
        up, lo = orig.get(up0, up0), orig.get(lo0, lo0)
        if (up, lo) in done:
            note("drop %d -> %d left out: it is drop %d -> %d (variants)" % (up0, lo0, up, lo))
            continue
        if up == lo:
            note("drop %d -> %d left out: a room to itself" % (up0, lo0))
            continue
        hu, hl = get_hm(up0), get_hm(lo0)
        if not hu or not hl:
            continue
        pits = {q for q, v in hu.items() if not v & 0x4000 and v & 0x3F == HOLE}
        if pits:
            done.add((up, lo))
        while pits:
            q = [min(pits)]
            hole = set(q)
            pits.discard(q[0])
            while q:
                x, y = q.pop()
                for n in ((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                    if n in pits:
                        pits.discard(n); hole.add(n); q.append(n)
            mx, my = sum(t[0] for t in hole) / len(hole), sum(t[1] for t in hole) / len(hole)
            x1, y1 = min(hole, key=lambda t: (not (t in hl and not hl[t] & 0x4000 and clear(lo, t) and clear(up, t)), (t[0] - mx) ** 2 + (t[1] - my) ** 2, t))
            free = [t for t, v in hl.items() if not v & 0x4000]
            if not free:
                continue
            x2, y2 = min(free, key=lambda t: (abs(t[0] - x1) + abs(t[1] - y1), t))
            if (x2, y2) != (x1, y1) and abs(x1 - x2) != abs(y1 - y2):   # (the hole beyond the room below's floor: one falls in over that edge,
                # the way from where one lands toward the hole, out of the room above; 203 N of 189: 203's
                # pit is S of its floor, past a wall; one lands on 189's S edge)
                q = (0 if x1 > x2 else 1) if abs(x1 - x2) > abs(y1 - y2) else (2 if y1 > y2 else 3)
                off_way[(up, x1, y1, lo)] = q
            conns.append(dict(r1=up, x1=x1, y1=y1, r2=lo, x2=x2, y2=y2, e1=0, e2=0, addr=FALL_TABLE))
            fall_ud[(up, x1, y1, lo)] = -1
            fall_ud[(lo, x2, y2, up)] = 1
            # A ladder down the hole (a ladder tile in the hole of the room above, or by where one lands in the room below):
            # its way from the ROM, up it out of the room below, down it out of the room above (as stairs: up N / E)
            lad = [hu[t] & 0x3F for t in sorted(hu) if (hu[t] & 0x3F) in LADDER_SIDE and any(max(abs(t[0] - h[0]), abs(t[1] - h[1])) <= 1 for h in hole)]
            lad = lad or [hl[t] & 0x3F for t in sorted(hl, key=lambda t: (abs(t[0] - x2) + abs(t[1] - y2), t)) if (hl[t] & 0x3F) in LADDER_SIDE and max(abs(t[0] - x2), abs(t[1] - y2)) <= 2]
            if lad:
                ladder_own.add((up, x1, y1, lo))
                ladder_side[(lo, x2, y2, up)] = LADDER_SIDE[lad[0]]
                ladder_side[(up, x1, y1, lo)] = LADDER_SIDE[lad[0]] ^ 1
                ladder_pair.setdefault((up, lo), LADDER_SIDE[lad[0]])
    # The other holes between two rooms a ladder joins: its way too (a drop takes the ladder's
    # direction: 803 - 805 goes E - W; 803's pit has no ladder, its shaft to 805 does)
    for c in conns:
        if c["addr"] == FALL_TABLE and (c["r1"], c["r2"]) in ladder_pair:
            e1, e2 = (c["r1"], c["x1"], c["y1"], c["r2"]), (c["r2"], c["x2"], c["y2"], c["r1"])
            if e1 not in ladder_side:
                ladder_side[e2] = ladder_pair[(c["r1"], c["r2"])]
                ladder_side[e1] = ladder_pair[(c["r1"], c["r2"])] ^ 1
    # Drops between the same two rooms on the same ground at both ends are one connection: only the first is kept (one with a
    # ladder first). Same ground: on foot from the edge of one hole to the other's and back in the room above, from one landing
    # to the other and back in the room below; down any height, up 1 step at the most (drop lines on the same
    # reachable ground are superfluous, only one of them is needed; tested in
    # the game: Nigel jumps up one step, not 2). 278 - 280: 2 -> 1, 185 - 207: 3 -> 2, 292 - 310: 5 -> 2,
    # 373 - 374: 4 -> 2
    def walk_from(room, starts, up=1):
        hm = get_hm(room) or {}
        seen, q = set(starts), list(starts)
        while q:
            x, y = q.pop()
            h = (hm[(x, y)] >> 8) & 0x0F
            for dx, dy in DIRS:
                n = (x + dx, y + dy)
                v = hm.get(n)
                if v is None or n in seen or v & 0x4000 or (v & 0x3F) == HOLE or ((v >> 8) & 0x0F) - h > up:
                    continue
                seen.add(n); q.append(n)
        return seen

    def hole_rim(room, t):   # the floor tiles round hole tile t's hole
        hm = get_hm(room) or {}
        hole, q, rim = {t}, [t], set()
        while q:
            x, y = q.pop()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (x + dx, y + dy)
                    v = hm.get(n)
                    if v is None or v & 0x4000:
                        continue
                    if (v & 0x3F) == HOLE:
                        if n not in hole:
                            hole.add(n); q.append(n)
                    elif abs(dx) + abs(dy) == 1:
                        rim.add(n)
        return rim
    by_drop = {}
    for c in conns:
        if c["addr"] == FALL_TABLE:
            by_drop.setdefault((c["r1"], c["r2"]), []).append(c)
    gone = []
    for (up, lo), cs in sorted(by_drop.items()):
        if len(cs) < 2:
            continue
        cs = sorted(cs, key=lambda c: (c["r1"], c["x1"], c["y1"], c["r2"]) not in ladder_side)   # (one with a ladder first; else ROM order)
        ups = [hole_rim(up, (c["x1"], c["y1"])) for c in cs]
        wu = [walk_from(up, u) for u in ups]
        wl = [walk_from(lo, {(c["x2"], c["y2"])}) for c in cs]
        kept = []
        for i, c in enumerate(cs):
            j = next((j for j in kept if wu[i] & ups[j] and wu[j] & ups[i] and (cs[j]["x2"], cs[j]["y2"]) in wl[i] and (c["x2"], c["y2"]) in wl[j]), None)
            if j is None:
                kept.append(i)
            else:
                gone.append(c)
                note("drop %d -> %d at (%d,%d) left out: the same ground as its drop at (%d,%d), both rooms" % (up, lo, c["x1"], c["y1"], cs[j]["x1"], cs[j]["y1"]))
    conns[:] = [c for c in conns if not any(c is g for g in gone)]
    # Ladders (LADDER_STAIRS; e.g. 630 - 663, a drop with a ladder: ladders count
    # as normal stairs, not drops): a drop whose own hole has a ladder is a connection like
    # stairs: up out of the room below, down out of the room above, the ladder's way; not lined up as a drop. A hole without one
    # between the same rooms stays a drop
    if LADDER_STAIRS:
        lads = []
        for c in conns:
            e1, e2 = (c["r1"], c["x1"], c["y1"], c["r2"]), (c["r2"], c["x2"], c["y2"], c["r1"])
            if c["addr"] == FALL_TABLE and e1 in ladder_own:
                c["addr"] = LADDER_REC
                ladder_ud[e1] = fall_ud.pop(e1, -1); ladder_ud[e2] = fall_ud.pop(e2, 1)
                lads.append("%d - %d" % (c["r1"], c["r2"]))
        if lads:
            note("ladders as stairs, not drops: %s" % ", ".join(lads))
    # Test connections (e.g. 224 - 21: a far exit, as a randomizer would make;
    # env TUESDAY_TEST_CONN="224-21,a-b"): a record between plain floor tiles, each the free tile with no floor type
    # nearest the middle of the room's own tiles (reached from its record ends), so its way is guessed as a warp pad's
    for pr in filter(None, os.environ.get("TUESDAY_TEST_CONN", "").split(",")):
        ra, rb = (int(v) for v in pr.split("-"))
        ends = []
        for r in (ra, rb):
            hm = get_hm(r) or {}
            q = [(c["x%d" % me], c["y%d" % me]) for c in conns for me in (1, 2) if c["r%d" % me] == r and (c["x%d" % me], c["y%d" % me]) in hm]
            reg = set(q)
            while q:
                x, y = q.pop()
                for dx, dy in DIRS:
                    n = (x + dx, y + dy)
                    if n in hm and n not in reg and not hm[n] & 0x4000:
                        reg.add(n); q.append(n)
            plain = [t for t in reg if hm[t] & 0x3F == 0]
            if not plain:
                break
            mx, my = sum(t[0] for t in reg) / len(reg), sum(t[1] for t in reg) / len(reg)
            ends.append(min(plain, key=lambda t: ((t[0] - mx) ** 2 + (t[1] - my) ** 2, t)))
        if len(ends) == 2:
            conns.append(dict(r1=ra, x1=ends[0][0], y1=ends[0][1], r2=rb, x2=ends[1][0], y2=ends[1][1], e1=0, e2=0, addr=0))
            note("test connection %d (%d,%d) - %d (%d,%d) added (TUESDAY_TEST_CONN)" % (ra, ends[0][0], ends[0][1], rb, ends[1][0], ends[1][1]))
    doors = {}
    for c in conns:
        for me, ot in ((1, 2), (2, 1)):
            d = (c["x%d" % me], c["y%d" % me], c["r%d" % ot])
            if d not in doors.setdefault(c["r%d" % me], []):
                doors[c["r%d" % me]].append(d)
    # (a room with no record in the connection table, reached only by a scene's warp: data/ap_locks.json script_warps; its end is
    # its door, so the room is in the export and on the map; e.g. Nole's arena 111 from the Gola warp in 421, else missing from the map
    # and from 421's connections)
    warp_seed = {}
    for f in (os.path.join(HERE, "ap_locks.json"), os.path.join(HERE, "..", "..", "data", "ap_locks.json")):
        if os.path.isfile(f):
            for sw in json.load(open(f, encoding="utf-8")).get("script_warps", []):
                for (r, x, y), (ot, _, _) in ((sw["from"], sw["to"]), (sw["to"], sw["from"])):
                    if r not in doors:
                        doors[r] = [(x, y, ot)]
                    else:   # (and the room's tiles reach its end: 421's Gola warp at 23,22 lies in a part not joined to its
                        # door to 114: the warp starts from 23,22 in 421)
                        warp_seed.setdefault(r, set()).add((x, y))
            break
    def stairs_end(room, x, y):   # -> (a stairs door, +1 = it is at the top of the stairs / -1 the bottom / 0 unclear)
        hm = get_hm(room)
        v = hm.get((x, y)) if hm else None
        if v is None:
            return False, 0
        for k in (1, 2, 3):   # the room's floor next to it: the middle height of the nearest ring of plain floor cells
            ring = sorted((w >> 8) & 0x0F for dx in range(-k, k + 1) for dy in range(-k, k + 1) if max(abs(dx), abs(dy)) == k
                          for w in [hm.get((x + dx, y + dy))] if w is not None and not w & 0x4000 and (w & 0x3F) not in (STAIRS, HOLE))
            if ring:
                hd, fl = (v >> 8) & 0x0F, ring[len(ring) // 2]   # (height = low 4 bits, 0x20 = NPC-blocked; holes are no floor: 370 - 381)
                return (v & 0x3F) == STAIRS, (hd > fl) - (hd < fl)
        return (v & 0x3F) == STAIRS, 0

    # Stairs (e.g. 179 -> 174 is stairs down; floors from them group the map): a connection with a stairs
    # door cell (floor type 05) at either end; up or down from the heights (room-local, so per end): the end whose door
    # cell is above the floor next to it is the top of the stairs. In the ROM 108 of 112 such connections have both
    # ends agree. updown[(room, x, y, to)]: +1 = through this door is up, -1 down.
    updown = dict(fall_ud)
    updown.update(ladder_ud)
    for c in conns:
        a, b = stairs_end(c["r1"], c["x1"], c["y1"]), stairs_end(c["r2"], c["x2"], c["y2"])
        if a[0] or b[0]:
            u = (a[1] - b[1] > 0) - (a[1] - b[1] < 0)
            if u:
                updown[(c["r1"], c["x1"], c["y1"], c["r2"])] = u
                updown[(c["r2"], c["x2"], c["y2"], c["r1"])] = -u
    regs = {}

    # Cell colours (each filled cell gets its colour from the game data: the average colour of the
    # squares it represents): the room drawn from the ROM as the game draws it (Project-Friday tools/romrender.py: blocks,
    # tiles, palette line 0, plane priority; no sprites); each tile of the height map seen from above = the diamond of its
    # top at its own height (picture pixel U = 16 (x - y) + 1184, V = 8 (x + y) + 8 - 16 * height, U +-16, V +-8; 3 x 3
    # pixels in its middle, U +-6, V +-3; FORMATS.md
    # 'Height map = a real height field'), so a roof or a tree in front shows as on the screen; a cell = the mean colour of
    # those pixels over all its tiles that are not void (rooms' own and blocked alike). 0 = none (not a filled cell, nothing
    # drawn there)
    pts = [(du, dv) for du in (-6, 0, 6) for dv in (-3, 0, 3)]

    def cell_colours(room, hm, x0, y0, w, h, mask):
        try:
            g, _, pa, pb, getpal = romrender.rom_planes(rom, room, lit=True)   # (lit: a dark room as the lantern lights it, LabrynthLitPal; without the lantern such rooms are blacked out, the map uses the lit version)
        except Exception:
            print("rom_rooms.py: room %d: picture not readable, no cell colours" % room)
            return [0] * (w * h)
        tp = romrender.tile_cache(g["tiles"])

        def px(u, v):   # colour of picture pixel (u, v): A high, B high, A low, B low; None = backdrop or not the room's palette
            for pl, pr in ((pa, 1), (pb, 1), (pa, 0), (pb, 0)):
                t = pl.t.get((u // 8, v // 8))
                if t and t[2] == pr:
                    c = tp(t[0], t[3], t[4])[v % 8][u % 8]
                    if c:
                        return getpal(t[1], c) if t[1] == 0 else None
            return None
        out = []
        for cy in range(h):
            for cx in range(w):
                acc, n = [0, 0, 0], 0
                if mask[cy * w + cx]:
                    for tx in range(x0 + cx * TILES, x0 + cx * TILES + TILES):
                        for ty in range(y0 + cy * TILES, y0 + cy * TILES + TILES):
                            v = hm.get((tx, ty))
                            if v is None or v == 0x4000:
                                continue
                            u0, v0 = 16 * (tx - ty) + 1184, 8 * (tx + ty) + 8 - 16 * ((v >> 8) & 15)
                            for du, dv in pts:
                                c = px(u0 + du, v0 + dv)
                                if c:
                                    acc[0] += c[0]; acc[1] += c[1]; acc[2] += c[2]; n += 1
                out.append(((acc[0] // n) << 16 | (acc[1] // n) << 8 | acc[2] // n | 0x1000000) if n else 0)
        return out

    # (a door moved by data/ap_locks.json exit_marks fills the room from its moved cell, not the ROM record's: e.g. 128's
    # drop to 125 at 48,33 lies in the source of the room's tile swap, walled in off the room; tile swaps outside the room
    # stay hidden)
    mark_at = {}
    for f in (os.path.join(HERE, "ap_locks.json"), os.path.join(HERE, "..", "..", "data", "ap_locks.json")):
        if os.path.isfile(f):
            for m_ in json.load(open(f, encoding="utf-8")).get("exit_marks", []):
                mark_at[tuple(m_["exit"])] = tuple(m_["at"][:2])
            break

    def region(room):   # the room's tiles: the free tiles connected to its doors (4 neighbours, heights ignored)
        if room not in regs:
            hm = get_hm(room) or {}
            reg, q = set(), [c for c in {mark_at.get((room, x, y), (x, y)) for x, y, t in doors.get(room, ())} | warp_seed.get(room, set()) if c in hm]
            reg.update(q)
            while q:
                x, y = q.pop()
                for dx, dy in DIRS:
                    n = (x + dx, y + dy)
                    if n in hm and n not in reg and not hm[n] & 0x4000:
                        reg.add(n); q.append(n)
            regs[room] = reg
        return regs[room]

    def tiles_beyond(room, x, y, s):   # room tiles beyond tile (x, y) by side s, up to the end of the height map
        hm, reg, n, k = get_hm(room) or {}, region(room), 0, 1
        while (x + k * DIRS[s][0], y + k * DIRS[s][1]) in hm:
            n += (x + k * DIRS[s][0], y + k * DIRS[s][1]) in reg
            k += 1
        return n

    # Each door's way (in the game every connection is N <-> S or W <-> E, never at a right angle):
    # the door type (01..04), else the connection record's bits (room 1's way out, CONN_SIDE; in the ROM they match the
    # door type every time both are there), the other end the opposite way; an end with neither the other end's
    # opposite. Warp pads (08) and the few others with no way at either end (the way depends on how one steps on them;
    # e.g. 421's warp is at the end of a hallway, as is 114's, so W <-> E): the opposite pair with the fewest room
    # tiles beyond both ends, then the most behind them (where one comes from, as along a hallway)
    # The guessed ones come after all the others and do not take the way a door of the room less than a cell away
    # (fewer than TILES tiles each way) faces (e.g. 23's drop landed in 6 in the cell of 6's door to 5, both
    # went E, their lines on the same cells)
    side = {}
    guessed_way = set()   # (ends whose way the game gives nowhere, guessed below: rooms with
                          # guessed exit directions marked with a red square top right)
    way_open = set()   # (ends whose way the game gives nowhere, a drop's taken from stairs between the same rooms too: the layout
                       # may set it to the way of another line between the two rooms; e.g. 174 - 179's stairs have
                       # arrows, W and down, the drop undecided)
    free_way = set()   # (ends whose way is only guessed: no way in the game, not stairs or a drop; a warp
                       # without a direction: its estimated one is free to change)

    def one_way_in(e):   # an exit tile with only one free tile next to it (e.g. 638 - 639's exit in 639, a 1x1
        # square with only one side joined to the rest of the room, entered from that side): the way out
        # through it (away from that tile), else None
        r, x, y, t = e
        hm = get_hm(r) or {}
        free = [k for k, (dx, dy) in enumerate(DIRS) if (x + dx, y + dy) in hm and not hm[(x + dx, y + dy)] & 0x4000]
        return free[0] ^ 1 if len(free) == 1 and (x, y) in hm else None

    def near(e):   # the ways the doors set so far near door end e face
        r, x, y, t = e
        return {sd for (r2, x2, y2, t2), sd in side.items() if r2 == r and (x2, y2, t2) != (x, y, t) and max(abs(x2 - x), abs(y2 - y)) < TILES}
    for guess in (False, True):
        for c in conns:
            ends = ((c["r1"], c["x1"], c["y1"], c["r2"]), (c["r2"], c["x2"], c["y2"], c["r1"]))
            own = [ladder_side.get(e) for e in ends] if c["addr"] in (FALL_TABLE, LADDER_REC) else [DOOR_SIDE.get((get_hm(r) or {}).get((x, y), 0) & 0x3F) for r, x, y, t in ends]   # (a drop: its ladder's way, else guessed)
            bit = next((sd for b, sd in CONN_SIDE if c["e1"] & b), None)
            if own[0] is None and bit is not None:
                own[0] = bit
            if own[1] is None and bit is not None:
                own[1] = bit ^ 1
            if own[0] is None and own[1] is not None:
                own[0] = own[1] ^ 1
            if own[1] is None and own[0] is not None:
                own[1] = own[0] ^ 1
            if (own[0] is None) != guess:
                continue
            pair = [sd for (r2, x2, y2, t2), sd in side.items() if (r2, t2) == (ends[0][0], ends[0][3]) and (r2, x2, y2, t2) not in fall_ud]
            if guess:
                way_open.update(ends)
            if guess and c["addr"] != FALL_TABLE:   # (an exit with one way in: known, not guessed)
                w1 = [one_way_in(e) for e in ends]
                if w1[0] is not None and w1[1] is not None and w1[0] != w1[1] ^ 1:
                    w1 = [None, None]   # (the two ends disagree: guessed after all)
                if w1[0] is not None or w1[1] is not None:
                    own = [w1[0] if w1[0] is not None else w1[1] ^ 1, w1[1] if w1[1] is not None else w1[0] ^ 1]
                    for e, sd in zip(ends, own):
                        side.setdefault(e, sd)
                    way_open.difference_update(ends)
                    if os.environ.get("ONEWAYDBG"): print("ONEWAYDBG", c["r1"], c["r2"], own)
                    continue
            if guess and not (c["addr"] == FALL_TABLE and pair):   # (a drop taking the way of stairs / a door between the same
                guessed_way.update(ends)                            # rooms is known, not guessed; e.g. 178 - 182)
            if guess and c["addr"] == FALL_TABLE and ends[0] in off_way:
                own = [off_way[ends[0]], off_way[ends[0]] ^ 1]
                way_open.difference_update(ends); guessed_way.difference_update(ends)   # (known from the rooms, not a guess)
            elif guess and c["addr"] == FALL_TABLE and pair:   # (a drop between rooms a door or stairs also join: that one's way; e.g.
                way = max(pair, key=lambda w: (pair.count(w), w == 2))   # 612 W - E 625, 625 S - N 626, each also a drop);
                own = [way, way ^ 1]   # (theirs disagreeing: the most common, on a tie W out of the room above; e.g.
                                       # 174 W of 179: 174's stairs to 179 go N and E, the drop took the first, S)
            elif guess:
                A = [tiles_beyond(*ends[0][:3], q) for q in range(4)]
                B = [tiles_beyond(*ends[1][:3], q) for q in range(4)]
                al = range(4) if DROP_ANY_WAY and c["addr"] == FALL_TABLE else STAIRS_SIDES.get(updown.get(ends[0], 0), range(4))   # (a drop: S / W out of
                # the room above; DROP_ANY_WAY: any way)
                na, nb = near(ends[0]), near(ends[1])
                pref = STAIRS_SIDES.get(updown.get(ends[0], 0), range(4)) if c["addr"] == FALL_TABLE else range(4)   # (a drop: S / W out of the
                # room above preferred, DROP_SW_PREF tiles; S / W a preference, not a limit)
                own[0] = min(al, key=lambda q: ((q in na) + (q ^ 1 in nb), A[q] + B[q ^ 1] + (0 if q in pref else DROP_SW_PREF), -(A[q ^ 1] + B[q]), q))
                if os.environ.get("DROPGUESS") and c["addr"] == FALL_TABLE:
                    print("DROPGUESS %d-%d: %s -> %s" % (c["r1"], c["r2"], " ".join("%s:%d/%d+%d" % ("SNWE"[q], (q in na) + (q ^ 1 in nb), A[q] + B[q ^ 1], 0 if q in pref else DROP_SW_PREF) for q in al), "SNWE"[own[0]]))
                own[1] = own[0] ^ 1
                if c["addr"] != FALL_TABLE and not updown.get(ends[0]) and not updown.get(ends[1]):
                    free_way.update(ends)
            for e, sd in zip(ends, own):
                side.setdefault(e, sd)
    drops = {}   # (two rooms joined by more than one drop: every drop between them one way: 2 rooms
    for c in conns:   # with more than one drop line need not line up exactly but their directions are set to the
        if c["addr"] == FALL_TABLE and c["r1"] != c["r2"]:   # same; a single drop is lined up straight in the layout)
            drops.setdefault((min(c["r1"], c["r2"]), max(c["r1"], c["r2"])), []).append(c)
    for (ra, rb), cs in drops.items():
        if len(cs) < 2:
            continue
        ends = [((c["r1"], c["x1"], c["y1"], c["r2"]), (c["r2"], c["x2"], c["y2"], c["r1"])) if c["r1"] == ra else
                ((c["r2"], c["x2"], c["y2"], c["r1"]), (c["r1"], c["x1"], c["y1"], c["r2"])) for c in cs]
        ways = [side.get(e0) for e0, e1 in ends]
        known = [w for (e0, e1), w in zip(ends, ways) if w is not None and e0 not in way_open]
        pool = known or [w for w in ways if w is not None]
        if not pool:
            continue
        way = max(pool, key=lambda w: (pool.count(w), -pool.index(w)))
        for e0, e1 in ends:
            side[e0] = way; side[e1] = way ^ 1
        if os.environ.get("DROPDBG"):
            print("DROPWAY %d-%d: %d drops, ways %s -> %s" % (ra, rb, len(cs), "".join("SNWE"[w] if w is not None else "?" for w in ways), "SNWE"[way]))
    # Drops joined into a chain (a room one drop falls into, another falls out of) all fall one way, so the chain is one straight
    # line (connected drops all one straight line, e.g. 756 750 752: 752 S into 750, 750 W
    # into 756): a way not in the game takes the chain's way: the one the game gives its drops (most of them), else the most
    # guessed; a way the game gives stays
    dsets = {}
    def droot(r):
        while dsets.setdefault(r, r) != r:
            r = dsets[r]
        return r
    for (ra, rb) in drops:
        dsets[droot(ra)] = droot(rb)
    chains = {}
    for c in (c for cs in drops.values() for c in cs):
        chains.setdefault(droot(c["r1"]), []).append(c)
    for cs in (chains.values() if DROP_CHAIN_WAY else ()):
        if len({(c["r1"], c["r2"]) for c in cs}) < 2:
            continue   # (one pair: the rule above)
        ends = [((c["r1"], c["x1"], c["y1"], c["r2"]), (c["r2"], c["x2"], c["y2"], c["r1"])) for c in cs]   # (r1 the room above)
        ways = [side.get(e0) for e0, e1 in ends]
        known = [w for (e0, e1), w in zip(ends, ways) if w is not None and e0 not in way_open and e1 not in way_open]
        # (no way from the game: the axis most doors / stairs between two of its rooms one drops between take, S / W out of the
        # room above; e.g. 533 on the left: 808 - 815's guesses tied 6 S to 6 W, W taken
        # first laid the tower W - E, 815 and 533 under it at the W end; their doors go N - S 6 times, W - E twice)
        pairs = {frozenset((c["r1"], c["r2"])) for c in cs}
        axis = [side[e] & 2 for c in conns if c["addr"] != FALL_TABLE and frozenset((c["r1"], c["r2"])) in pairs
                for e in [(c["r1"], c["x1"], c["y1"], c["r2"])] if e in side and e not in way_open]
        pool = known or ([max((0, 2), key=lambda a: (axis.count(a), a))] if axis and axis.count(0) != axis.count(2) else [w for w in ways if w is not None])
        if not pool:
            continue
        way = max(pool, key=lambda w: (pool.count(w), -pool.index(w)))
        for e0, e1 in ends:
            if e0 in way_open or e1 in way_open:
                side[e0] = way; side[e1] = way ^ 1
        if os.environ.get("DROPDBG"):
            print("DROPCHAIN %s: ways %s -> %s" % (" ".join("%d>%d" % (c["r1"], c["r2"]) for c in cs), "".join("SNWE"[w] if w is not None else "?" for w in ways), "SNWE"[way]))
    by_pair = {}   # (two rooms joined by several connections whose ways differ: marked as guessed too: 2 or more
    for c in conns:   # connections between 2 rooms whose exit directions differ, coloured red)
        e = (c["r1"], c["x1"], c["y1"], c["r2"]) if c["r1"] <= c["r2"] else (c["r2"], c["x2"], c["y2"], c["r1"])
        by_pair.setdefault((min(c["r1"], c["r2"]), max(c["r1"], c["r2"])), []).append(c)
    for (ra, rb), cs in by_pair.items():
        ways = {side.get((c["r1"], c["x1"], c["y1"], c["r2"]) if c["r1"] == ra else (c["r2"], c["x2"], c["y2"], c["r1"])) for c in cs}
        if len(cs) > 1 and len(ways) > 1:   # (no longer marked: the layout places the room by each of their ways and keeps the best, the
            pass                             # ways not in the game set to it; such mismatching rooms count as solved)
            if os.environ.get("MIXDBG"): print("MIXDBG", ra, rb, sorted(w for w in ways if w is not None))
    out = {}
    for room, dl in sorted(doors.items()):
        hm = get_hm(room)
        if hm is None:
            print("rom_rooms.py: room %d: height map not readable, no shape" % room)
            continue
        reg = set(region(room))
        if not reg:
            continue
        # Where the cells start (e.g. 424's doors to 512 are 3 tiles apart both ways, like 451's to 534, but
        # 424's cells started on an odd tile and the doors fell 1 cell apart, 451's 2): from the room's first tile or 1
        # tile before it, each way, so the doors lie as far apart in cells as in tiles (a gap of n tiles = n / TILES cells,
        # rounded up; a cell short weighs 1 / that squared, twice for two doors to the same room, whose lines run side by
        # side), then the fewest cells; the records of one wide door (same room, up to 2 tiles apart) do not count
        def cells_of(x0, y0):
            c = {}
            for x, y in reg:
                c[((x - x0) // TILES, (y - y0) // TILES)] = c.get(((x - x0) // TILES, (y - y0) // TILES), 0) + 1
            return sum(1 for v in c.values() if v >= 2)

        def squeezed(x0, y0):
            n = 0
            for i, (xa, ya, ta) in enumerate(dl):
                for xb, yb, tb in dl[i + 1:]:
                    if ta == tb and max(abs(xa - xb), abs(ya - yb)) <= 2:
                        continue
                    for a_, b_, o in ((xa, xb, x0), (ya, yb, y0)):
                        if abs(a_ - b_) < TILES:
                            continue   # (less than a cell apart: 0 or 1 cell, both right)
                        want = -(-abs(a_ - b_) // TILES)   # (a cell short counts more the closer the doors are)
                        n += max(0, want - abs((a_ - o) // TILES - (b_ - o) // TILES)) / max(1, want) ** 2 * (2 if ta == tb else 1)
            return n
        mx, my = min(p[0] for p in reg), min(p[1] for p in reg)
        x0, y0 = min(((mx - sx, my - sy) for sx in range(TILES) for sy in range(TILES)),
                     key=lambda o: (squeezed(*o), cells_of(*o), mx - o[0] + my - o[1]))
        w, h = (max(p[0] for p in reg) - x0) // TILES + 1, (max(p[1] for p in reg) - y0) // TILES + 1
        cnt = {}
        for x, y in reg:
            k = ((x - x0) // TILES, (y - y0) // TILES)
            cnt[k] = cnt.get(k, 0) + 1

        def beyond(x, y, s):   # room tiles beyond (x, y) in direction s, and how far the height map goes
            n = k = 0
            while (x + (k + 1) * DIRS[s][0], y + (k + 1) * DIRS[s][1]) in hm:
                k += 1
                n += (x + k * DIRS[s][0], y + k * DIRS[s][1]) in reg
            return n, k

        def on_edge(x, y, s):   # the room ends within 2 tiles past the door (a house door: the walkable tile in its wall) and does not come back
            ray = []
            k = 1
            while (x + k * DIRS[s][0], y + k * DIRS[s][1]) in hm:
                ray.append((x + k * DIRS[s][0], y + k * DIRS[s][1]) in reg)
                k += 1
            gap = next((i for i, v in enumerate(ray) if not v), len(ray))
            return gap <= 2 and not any(ray[gap:])
        ds, ud, known = [], [], []   # (known: the door's way is set above)
        for x, y, to in dl:
            s = side.get((room, x, y, to))   # (e.g. 451's plain door to 446 went E, where no tiles are beyond it;
            known.append(s is not None)      # 446's end is a door NW, so SE)
            if s is None:
                s = min(range(4), key=lambda s: beyond(x, y, s))
            cx, cy = min(w - 1, max(0, (x - x0) // TILES)), min(h - 1, max(0, (y - y0) // TILES))
            cnt[(cx, cy)] = TILES * TILES
            ds.append([cx, cy, s, int(on_edge(x, y, s)), to, x, y])
            ud.append(0 if DROP_ANY_WAY and (room, x, y, to) in fall_ud else updown.get((room, x, y, to), 0))
        face = [d[2] for d in ds]   # (the way each door faces in the game)
        mask = [int(cnt.get((cx, cy), 0) >= 2) for cy in range(h) for cx in range(w)]
        col = cell_colours(room, hm, x0, y0, w, h, mask)

        def run(x, y, s):   # room tiles from door tile (x, y) by side s before the first one outside the room
            k = 0
            while (x + (k + 1) * DIRS[s][0], y + (k + 1) * DIRS[s][1]) in reg:
                k += 1
            return k

        def ray(cx, cy, s):   # map cells from the door's cell out by side s: (cells of the room before the first free one, room cells after it)
            cells, k = [], 1
            while 0 <= cx + k * DIRS[s][0] < w and 0 <= cy + k * DIRS[s][1] < h:
                cells.append(mask[(cy + k * DIRS[s][1]) * w + cx + k * DIRS[s][0]])
                k += 1
            gap = next((i for i, v in enumerate(cells) if not v), len(cells))
            return gap, sum(cells[gap:])

        # Every door goes out the way it faces in the game, from where it is in the room (no more
        # sending doors inside the room to the nearest edge, following a door next to it, or moving doors whose ways
        # meet). The doors without a way in the game (stairs, warp pads, plain doors at both ends): the side whose line
        # leaves cleanly after the fewest room cells (stairs: S / W down, N / E up, STAIRS_SIDES), then the fewest room
        # tiles. A door whose way out runs over another door, or comes back into its room after leaving it (592: doors
        # further S that face N, behind the doors at the N edge), goes 1 cell its way, then turns to the nearest edge
        # across whose way from there is clean and runs over no door (TURN_BIT, the way it goes first in TURN_SHIFT)
        # Nor the way another door in its cell faces (e.g. 23's drop landed in 6 in the cell of 6's door to 5,
        # both went E, their lines on the same cells): the doors whose way the game gives, and those set before it
        done = list(known)
        for i, (d, u, kn) in enumerate(zip(ds, ud, known)):
            if kn:
                continue
            al = STAIRS_SIDES.get(u, range(4))
            used = {e[2] for e, dn in zip(ds, done) if dn and e is not d and (e[0], e[1]) == (d[0], d[1])}
            ok = [s for s in range(4) if not ray(d[0], d[1], s)[1] and s in al] or [s for s in range(4) if not ray(d[0], d[1], s)[1]] or list(range(4))
            ok = [s for s in ok if s not in used] or ok
            d[2] = min(ok, key=lambda s: (ray(d[0], d[1], s)[1], ray(d[0], d[1], s)[0], run(d[5], d[6], s), s != d[2], s))
            done[i] = True
        # The lines in the box keep the rule of all lines (e.g. 599's and 596's lines in 592 both turned E
        # on the same cells): no two run along each other, so a door that turns goes as many cells its way as it
        # needs (fewest first) before it turns; the straight ones are placed first, the others nearest their edge first
        # The records of one door are one (e.g. 86 -> 94 is one exit and 94 -> 86 one exit; the wide door's two
        # records in 94, tiles 15 and 17, fell in two NEAR cells, the second turned E off the first's way N, and the two
        # sides made two exits, two lines): the records to the same room facing the same way in the same NEAR x NEAR
        # cells or up to 2 tiles from one of them; the first of them stands for the door, the others only add its tiles.
        # A way the game does not give (stairs, warp pads, plain doors at both ends) is guessed per record, so it does not
        # have to match (e.g. 36 - 74 had 2 lines, the stairs' two records 2 tiles apart in each room)
        gid = list(range(len(ds)))
        for i, (d, f) in enumerate(zip(ds, face)):
            for j in range(i):
                e = ds[j]
                if gid[j] == j and e[4] == d[4] and (face[j] == f or not (known[i] and known[j])) and ((e[0] // NEAR, e[1] // NEAR) == (d[0] // NEAR, d[1] // NEAR) or
                        any(max(abs(x - d[5]), abs(y - d[6])) <= 2 for (x, y), g in zip(((q[5], q[6]) for q in ds), gid) if g == j)):
                    gid[i] = j
                    break
        grp = [(gid[i],) for i in range(len(ds))]
        # Every door's line goes straight out its way (the layout puts each room straight out of the door
        # that leads to it; lines may run over rooms and other lines), so no door turns in its room any more
        tk, t2, alt = [0] * len(ds), [0] * len(ds), [-1] * len(ds)
        # one exit per door (grp: a wide door has several records, which the map took for several exits; e.g.
        # 424's two doors to 512, 3 tiles apart, one facing NE and one NW, are two exits)
        one, tl, tn, tn2, ta = {}, {}, {}, {}, {}
        for d, u, f, t, t_2, a, k in zip(ds, ud, face, tk, t2, alt, grp):
            one.setdefault(k, tuple(d[:5]) + (u,))
            tl.setdefault(k, []).append((d[5], d[6]))
            tn.setdefault(k, max(t, 0))
            tn2.setdefault(k, t_2)
            ta.setdefault(k, a)
        # A door whose first step out (the 1 cell every line goes straight out of its door) is on another door's cell of
        # the room (e.g. 171's exit to 637, 2 - 3 tiles behind its E door to 172 in the same row, both E: its
        # line's first step was on that door) goes 1 cell sideways (then 2, 3; +1 before -1), to a cell of the room with no
        # door whose first step is on no door, and that is no other door's first step (e.g. 625's door
        # to 612 moved onto the first step of its door to 612 facing S). Only then: not for a door further along the way
        dl = list(one.values())

        def step(cx, cy, sd):   # the cell one step from cell (cx, cy) by way sd
            return cx + DIRS[sd][0], cy + DIRS[sd][1]

        def cells(i):   # the cells of the other doors than door i
            return {(e[0], e[1]) for j, e in enumerate(dl) if j != i}
        for i, d in enumerate(dl):
            if step(*d[:3]) not in cells(i) or (d[0], d[1]) in cells(i):
                continue   # (its first step clear, or sharing its cell with another door: the check below prints it)
            sx, sy = DIRS[d[2] ^ 2]   # (sideways: N/S for a W/E door and the other way round)
            for k in (1, -1, 2, -2, 3, -3):
                nx, ny = d[0] + k * sx, d[1] + k * sy
                if (0 <= nx < w and 0 <= ny < h and mask[ny * w + nx] and (nx, ny) not in cells(i) and step(nx, ny, d[2]) not in cells(i)
                        and all(step(*e[:3]) != (nx, ny) for j, e in enumerate(dl) if j != i)):
                    note("room %d: door to %d moved from cell (%d,%d) to (%d,%d): its first step %s was on another door" % (room, d[4], d[0], d[1], nx, ny, "SNWE"[d[2]]))
                    dl[i] = (nx, ny) + tuple(d[2:])
                    break
        # A door whose line has to turn on another door's first step (e.g. 125's N door to 130 and S door
        # to 123, 3 cells apart in a row facing each other, with its E door's way across between them: both lines had to
        # turn in one cell) goes sideways the same way. Where a line out of door i may turn: the cells on its way out, in
        # the room, up to the first door cell, that no other door's way out crosses (a straight line through it there);
        # when that is one cell only (no door at the room's edge ahead of it), it has to turn there
        def ways_across(i):   # the cells other doors' lines cross straight, at a right angle to door i's way
            c = set()
            for j, e in enumerate(dl):
                if j == i or (e[2] < 2) == (dl[i][2] < 2):
                    continue
                x, y = step(*e[:3])
                while 0 <= x < w and 0 <= y < h:
                    c.add((x, y)); x, y = step(x, y, e[2])
            return c

        def forced(i):   # the one cell door i's line has to turn in, or None
            x, y = step(*dl[i][:3])
            across, doors, ok = ways_across(i), cells(i), []
            while 0 <= x < w and 0 <= y < h:
                if (x, y) in doors:
                    return ok[0] if len(ok) == 1 else None
                if (x, y) not in across:
                    ok.append((x, y))
                x, y = step(x, y, dl[i][2])
            return None   # (it can go on out of the room)

        def stuck(i):   # door i's line has to turn on another door's first step
            f = forced(i)
            return f is not None and any(step(*e[:3]) == f for j, e in enumerate(dl) if j != i)
        for i, d in enumerate(dl):
            if not stuck(i):
                continue
            sx, sy = DIRS[d[2] ^ 2]
            for k in (1, -1, 2, -2, 3, -3):
                nx, ny = d[0] + k * sx, d[1] + k * sy
                if not (0 <= nx < w and 0 <= ny < h and mask[ny * w + nx] and (nx, ny) not in cells(i) and step(nx, ny, d[2]) not in cells(i)
                        and all(step(*e[:3]) != (nx, ny) for j, e in enumerate(dl) if j != i)):
                    continue
                old = dl[i]
                dl[i] = (nx, ny) + tuple(d[2:])
                if any(stuck(j) for j in range(len(dl))):
                    dl[i] = old
                    continue
                note("room %d: door to %d moved from cell (%d,%d) to (%d,%d): its line had to turn on another door's first step" % (room, d[4], d[0], d[1], nx, ny))
                break
        one = dict(zip(one.keys(), dl))
        out[room] = dict(alt=list(ta.values()), x0=x0, y0=y0, w=w, h=h, mask=mask, col=col, doors=list(one.values()), tiles=list(tl.values()), turn=list(tn.values()), turn2=list(tn2.values()))
    # 451's two doors to 533 were once paired with 533's in their order along the edges, so the two lines
    # crossed; the ROM says which door leads to which: pair[i] = the index of the door that room's door i leads to in
    # the other room (-1 = not known)
    at = {}
    for room, sh in out.items():
        sh["pair"] = [-1] * len(sh["doors"])
        for i, ts in enumerate(sh["tiles"]):
            for x, y in ts:
                at.setdefault((room, x, y, sh["doors"][i][4]), i)
    for c in conns:
        i1, i2 = at.get((c["r1"], c["x1"], c["y1"], c["r2"])), at.get((c["r2"], c["x2"], c["y2"], c["r1"]))
        if i1 is not None and i2 is not None:
            if out[c["r1"]]["pair"][i1] < 0:
                out[c["r1"]]["pair"][i1] = i2
            if out[c["r2"]]["pair"][i2] < 0:
                out[c["r2"]]["pair"][i2] = i1
    # Two rooms joined by several drops: lined up as their first (a ladder one first): the landing door of each other drop slides,
    # on the ground one walks to from where one lands (up 1 step at the most), to the cell in line with its hole across the way
    # (some connections use a different tile for the drop and the landing; the area one lands on is known, so the
    # landing slides to match the drop: each room's
    # cells start at its own tile, 6 at tile x 22, 23 at 21, so holes over each other fell into cells 1 apart either way)
    for (ra, rb), cs in sorted(drops.items()):
        if len(cs) < 2 or ra not in out or rb not in out:
            continue
        A, B = out[ra], out[rb]
        dd = []
        for c in sorted(cs, key=lambda c: (c["r1"], c["x1"], c["y1"], c["r2"]) not in ladder_side):
            ea, eb = ((c["x1"], c["y1"]), (c["x2"], c["y2"])) if c["r1"] == ra else ((c["x2"], c["y2"]), (c["x1"], c["y1"]))
            ia, ib = at.get((ra,) + ea + (rb,)), at.get((rb,) + eb + (ra,))
            if ia is not None and ib is not None and all(q[:2] != (ia, ib) for q in dd):
                dd.append((ia, ib, c))
        if len(dd) < 2:
            continue
        sd = A["doors"][dd[0][0]][2]
        if any(A["doors"][ia][2] != sd or B["doors"][ib][2] != sd ^ 1 for ia, ib, c in dd):
            continue   # (not all one way)
        k = 1 if sd < 2 else 0   # (the cell coordinate across the way)
        want = A["doors"][dd[0][0]][k] - B["doors"][dd[0][1]][k]
        for ia, ib, c in dd[1:]:
            if A["doors"][ia][k] - B["doors"][ib][k] == want:
                continue
            land_a = c["r2"] == ra   # (the room one lands in: its door slides)
            L, il, lroom = (A, ia, ra) if land_a else (B, ib, rb)
            need = B["doors"][ib][k] + want if land_a else A["doors"][ia][k] - want
            ground = walk_from(lroom, {(c["x2"], c["y2"])})
            x0, y0 = L["x0"], L["y0"]
            cells = {((x - x0) // TILES, (y - y0) // TILES) for x, y in ground}
            taken = {(d[0], d[1]) for j, d in enumerate(L["doors"]) if j != il}
            d0 = L["doors"][il]
            cand = [q for q in cells if q[k] == need and 0 <= q[0] < L["w"] and 0 <= q[1] < L["h"] and L["mask"][q[1] * L["w"] + q[0]] and q not in taken]
            if not cand:
                note("drops %d - %d: landing at (%d,%d) in %d not slid: no cell in line on its ground" % (ra, rb, c["x2"], c["y2"], lroom))
                continue
            q = min(cand, key=lambda q: (abs(q[0] - d0[0]) + abs(q[1] - d0[1]), q))
            L["doors"][il] = q + tuple(d0[2:])
            note("drops %d - %d: landing door in %d slid from cell (%d,%d) to (%d,%d), in line with its hole" % (ra, rb, lroom, d0[0], d0[1], q[0], q[1]))
    # Two rooms joined by several drops: a drop whose straight line overlaps another of them, or runs over another door of its
    # rooms, moves its door 1 cell (N first, then S, W, E, then aslant), its door in the other room the same (so the two stay
    # as lined up as they were); kept when it is in both rooms, on no other door, and the problems are fewer; north-most first
    # (e.g. 6 - 23, two of 6's drops in one row, (3,3) and (3,0), both E: the north-most exit on 6 tries
    # moving one cell up, the connected exit on 23 moves with it, then it checks for
    # problems and if none keeps it and goes on)
    for (ra, rb), cs in sorted(drops.items()):
        if len(cs) < 2 or ra not in out or rb not in out:
            continue
        A, B = out[ra], out[rb]
        dd = []
        for c in cs:
            ea, eb = ((c["x1"], c["y1"]), (c["x2"], c["y2"])) if c["r1"] == ra else ((c["x2"], c["y2"]), (c["x1"], c["y1"]))
            ia, ib = at.get((ra,) + ea + (rb,)), at.get((rb,) + eb + (ra,))
            if ia is not None and ib is not None and (ia, ib) not in dd:
                dd.append((ia, ib))
        if len(dd) < 2:
            continue

        def inside(sh, x, y):
            return 0 <= x < sh["w"] and 0 <= y < sh["h"] and sh["mask"][y * sh["w"] + x]

        def path(sh, i, sd):   # door i's cells on its straight way out of its room (to the room's edge)
            x, y = sh["doors"][i][:2]
            c = []
            while True:
                x, y = x + DIRS[sd][0], y + DIRS[sd][1]
                if not (0 <= x < sh["w"] and 0 <= y < sh["h"]):
                    return c
                c.append((x, y))

        def problems():
            n, lane = 0, {}
            for ia, ib in dd:
                sd = A["doors"][ia][2]
                if B["doors"][ib][2] != sd ^ 1:
                    continue
                for sh, i, w in ((A, ia, sd), (B, ib, sd ^ 1)):   # (over another door of its room)
                    cells = {(d[0], d[1]) for j, d in enumerate(sh["doors"]) if j != i}
                    n += sum(1 for q in path(sh, i, w) if q in cells)
                k = (A["doors"][ia][1] if sd < 2 else A["doors"][ia][0], sd)   # (its lane across the way: two drops in one overlap)
                n += lane.get(k, 0); lane[k] = lane.get(k, 0) + 1
            return n
        moves = ((-1, 0), (1, 0), (0, 1), (0, -1), (-1, 1), (-1, -1), (1, 1), (1, -1))
        before = problems()
        for ia, ib in sorted(dd, key=lambda q: (A["doors"][q[0]][0], A["doors"][q[0]][1])):
            if not before:
                break
            for mx, my in moves:
                da, db = A["doors"][ia], B["doors"][ib]
                na, nb = (da[0] + mx, da[1] + my), (db[0] + mx, db[1] + my)
                if not (inside(A, *na) and inside(B, *nb)) or any((d[0], d[1]) == na for d in A["doors"]) or any((d[0], d[1]) == nb for d in B["doors"]):
                    continue
                A["doors"][ia], B["doors"][ib] = na + tuple(da[2:]), nb + tuple(db[2:])
                after = problems()
                if after < before:
                    note("drops %d - %d: doors moved %+d,%+d to (%d,%d) and (%d,%d), problems %d -> %d" % (ra, rb, mx, my, na[0], na[1], nb[0], nb[1], before, after))
                    before = after
                    break
                A["doors"][ia], B["doors"][ib] = da, db
    # Last, a check of the result: two doors of a room in one cell facing the same way (their lines would leave on the
    # same cells) are printed
    for room, sh in sorted(out.items()):
        at_cell = {}
        for d in sh["doors"]:
            at_cell.setdefault((d[0], d[1], d[2]), []).append(d[4])
        for (cx, cy, sd), to in sorted(at_cell.items()):
            if len(to) > 1:
                note("room %d: doors to %s in one cell (%d,%d), both facing %s" % (room, " and ".join(map(str, to)), cx, cy, "SNWE"[sd]))
    drop_end = {e for c in conns if c["addr"] == FALL_TABLE for e in ((c["r1"], c["x1"], c["y1"], c["r2"]), (c["r2"], c["x2"], c["y2"], c["r1"]))}   # (a drop's ends)
    if os.environ.get("DROPDBG"):
        print("DROPS", " ".join("%d-%d" % (c["r1"], c["r2"]) for c in conns if c["addr"] == FALL_TABLE))
    for room, sh in out.items():   # (per door: 1 when its way is only guessed, free_way)
        sh["free"] = [any((room, x, y, d[4]) in free_way for x, y in ts) for d, ts in zip(sh["doors"], sh["tiles"])]
        sh["open"] = [any((room, x, y, d[4]) in way_open for x, y in ts) for d, ts in zip(sh["doors"], sh["tiles"])]
        sh["drop"] = [any((room, x, y, d[4]) in drop_end for x, y in ts) for d, ts in zip(sh["doors"], sh["tiles"])]
        sh["guessed"] = sorted({d[4] for d, ts in zip(sh["doors"], sh["tiles"]) if any((room, x, y, d[4]) in guessed_way for x, y in ts)})   # (the rooms its doors with a guessed way lead to)
    # A door whose way is not in the game (open) between rooms a and b, on an axis along which a third room c has its doors to
    # a and b on one side: the way from c's door order (e.g. 215's exits were flipped, 216
    # belongs at the bottom: 215's E doors, to 195 N of the one to 216, but the guessed stairs 195 - 216 put 216 N
    # of 195, so 215's two lines had to cross or loop)
    order = {}   # (a, b) -> set of ways from a to b, 0 S / 1 N / 2 W / 3 E
    for c, sh in out.items():
        by = {}
        for d in sh["doors"]:
            by.setdefault((d[2], d[4]), []).append(d[1] if d[2] < 2 else d[0])   # (place along the side: y on a S/N side, x on W/E)
        for (sd, a), pa in by.items():
            for (sd2, b), pb in by.items():
                if sd2 != sd or a == b or a == c or b == c or len(pa) != 1 or len(pb) != 1 or pa[0] == pb[0]:
                    continue
                way = (2 if sd < 2 else 0) + (0 if pb[0] > pa[0] else 1)   # (along y on S/N sides: W (+Y) / E; along x: S (+X) / N)
                order.setdefault((a, b), set()).add(way)
    for a, sh in out.items():
        for i, d in enumerate(sh["doors"]):
            ways = order.get((a, d[4]), set())
            if not sh["open"][i] or len(ways) != 1:
                continue
            way = next(iter(ways))
            if (way < 2) != (d[2] < 2) or way == d[2]:
                continue   # (c's order is across this door's way, or agrees)
            ob = out.get(d[4])
            js = [j for j, e in enumerate(ob["doors"]) if e[4] == a and ob["open"][j]] if ob else []
            if sh["pair"][i] >= 0:
                js = [j for j in js if j == sh["pair"][i]]
            if len(js) != 1 or [e[4] for e in sh["doors"]].count(d[4]) != 1:
                continue   # (one door each way between the two only)
            note("room %d: open way to %d set %s (was %s) by the order of a third room's doors" % (a, d[4], "SNWE"[way], "SNWE"[d[2]]))
            sh["doors"][i] = d[:2] + (way,) + d[3:]
            e = ob["doors"][js[0]]
            ob["doors"][js[0]] = e[:2] + (way ^ 1,) + e[3:]
    # Floors: saved per room in map_rooms.json ("floor"), worked out by src/map/generate_floor_value.py (saved so
    # floors need not be remade; run by hand, never during the build). That
    # script runs this function with FLOOR_FIND set to its floor rules; the build reads the saved floors (none: 0)
    warp = lambda c: is_warp(c, get_hm)   # (a warp: no floor relation, left out)
    if FLOOR_FIND is not None:
        floor_of, clash = FLOOR_FIND(dict(conns=conns, updown=updown, fall_ud=fall_ud, get_hm=get_hm, out=out, note=note,
                                          is_warp=warp, FALL_TABLE=FALL_TABLE))
    else:
        floor_of = {i: r["floor"] for i, r in load_rooms().items() if "floor" in r}
        clash = []
        nof = sorted(r for r in out if r not in floor_of)
        if nof:
            note("floors: rooms without a saved floor (0; run src/map/generate_floor_value.py): %s" % ", ".join(map(str, nof)))
    for r, sh in out.items():
        sh["floor"] = floor_of.get(r, 0)
    ROM_EXTRA.clear()   # (for src/map/isomap_export.py: the cleaned records and what was worked out from them)
    ROM_EXTRA.update(conns=conns, doors=doors, side=side, updown=updown, fall_ud=fall_ud, region=region, get_hm=get_hm, is_warp=warp, rom=rom,
                     romrender=romrender, floor_of=floor_of, ladder_rec=LADDER_REC, fall_table=FALL_TABLE)
    return out, orig
