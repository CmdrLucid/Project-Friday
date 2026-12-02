#!/usr/bin/env python3
"""Isometric map (docs: the "Isometric Minimap Renderer Spec", 2026-11-05): the room data the new layout and renderer use,
read from the ROM at build time (src/map/rom_rooms.py does the cleaning of the records; this adds the tile level).

Per room: its floor, and every floor tile of it (the free tiles connected to its doors, as rom_rooms' region): tile x, y, its height
z in the spec's units (h/2 px per unit; the game's height step is 16 px = 2 units at the native 32 x 16 tile), its average top
colour and its top picture: the 32 x 16 diamond of the room's picture (Project-Friday tools/romrender.py, palette line 0, plane
priority, no sprites) at the tile's own height (picture pixel U = 16 (x - y) + 1184, V = 8 (x + y) + 8 - 16 * height). Per connection: both ends (room, tile x, y), each end's way out (0 S +X, 1 N -X, 2 W +Y, 3 E -Y)
and its kind: door, stairs (a stairs door at an end, up / down known), drop, ladder, warp (rom_rooms.is_warp: a warp pad, floor type 09, or plain floor at both ends).

usage: isomap_export.py ROM OUT_DIR   ->  OUT_DIR/rooms.json, OUT_DIR/tiles.bin
The pixels are worked out by src/map/isomap_pix.c (built with the staged zig as the other map tools: the loops
here took minutes, longest on Android), this file reads the ROM (Friday's romrender) and writes rooms.json.
tiles.bin: for every tile in rooms.json order, 32 x 16 pixels, 3 bytes each (row by row); pixels outside the diamond or with no
colour = the tile's average.
sides.bin: for every tile in the same order, its left half (columns 0..15) then right half (16..31): per column 16 * dl (dr) rows
below the diamond's lower edge, 3 bytes each; dl / dr (tile fields 5, 6) = height steps of side shown; fields 7, 8 = the sides'
average colours (-1 none).
fg.bin: for every tile in the same order, 64 bytes: one bit per pixel of its 32 x 16 top (bit py * 32 + qx), set where the
room's picture there comes from a high priority tile (scenery the game draws in front of everything: trees, cliff edges;
lines under it are drawn see-through); all of a blocked cell's (height map 0x4000)."""
import json, os, struct, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TW, TH = 32, 16   # native tile
PIECE = 2048   # (a split room's piece: map room PIECE + room; patch_map.py and isomap_draw.c know it too)


def ap_twoway():
    """the elevators of the logic's export (build/ap/rooms.json, env TUESDAY_AP_ROOMS: src/archipelago/ap_export.py's groups, with
    data/ap_locks.json er_groups) -> {frozenset((room, x, y) of both ROM ends)}; none known: empty (elevators drawn one way)"""
    rj = os.environ.get("TUESDAY_AP_ROOMS") or next((p for p in (os.path.join(HERE, "..", "..", "build", "ap", "rooms.json"), os.path.join(HERE, "..", "build", "ap", "rooms.json")) if os.path.isfile(p)), os.path.join(HERE, "..", "build", "ap", "rooms.json"))   # (the second: src/archipelago/tue_ap_rooms.py, a build without run_friday.py)
    if not os.path.isfile(rj):
        print("isomap_export: %s not found (run src/archipelago/ap_export.py): elevators drawn one way" % rj)
        return set()
    return {frozenset(tuple(e) for e in c["ends"]) for c in json.load(open(rj, encoding="utf-8"))["connections"]
            if c.get("er", [""])[0].startswith("elevator")}


def load_rom_rooms():
    """a fresh copy of src/map/rom_rooms.py (its globals: rom_rooms, ROM_EXTRA, FLOOR_FIND, ...)"""
    import importlib.util
    spec = importlib.util.spec_from_file_location("rom_rooms", os.path.join(HERE, "rom_rooms.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return vars(m)


def main():
    rom_path, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    pm = load_rom_rooms()
    out, orig = pm["rom_rooms"](rom_path)
    X = pm["ROM_EXTRA"]
    rom, romrender, get_hm, region = X["rom"], X["romrender"], X["get_hm"], X["region"]
    side, updown, is_warp = X["side"], X["updown"], X["is_warp"]
    STAIRS, HOLE = pm["STAIRS"], pm["HOLE"]
    rooms, conns = [], []
    sys.path.insert(0, HERE)
    import generate_floor_value
    ramps = set(generate_floor_value.ramp_rooms_of(rom_path))   # (worked out again, as the floors were: nothing saved)
    # The pixel work in C (reading each room took long in Python): per room its
    # region, height map, planes, tiles and palette line 0 into one input file, src/map/isomap_pix.c writes tiles.bin, sides.bin,
    # fg.bin and the kept tiles (the same bytes the Python loops wrote; they are described in isomap_pix.c)
    from array import array
    try:   # (the Android app's build screen: src/etc/lib_progress.py, staged next to us)
        sys.path[:0] = [HERE, os.path.join(HERE, "..", "etc")]
        from lib_progress import note
    except ImportError:
        def note(*a, **k):
            pass
    regs = {r: sorted(region(r)) for r in sorted(out)}
    # (a room drawn from another one's picture and height map: data/map_rooms.json "drawn_as", e.g. 523 as its variant 524, the one
    # with the way into 308; 523 itself lacks the connection to the dungeon)
    mr = os.path.join(HERE, "map_rooms.json")
    mr = mr if os.path.isfile(mr) else os.path.join(HERE, "..", "..", "data", "map_rooms.json")
    drawn_as = {r["id"]: r["drawn_as"] for r in json.load(open(mr, encoding="utf-8"))["rooms"] if "drawn_as" in r}
    # (a room in two pieces: data/map_rooms.json "split", 421's two hallways joined by a hidden warp: the game
    # couldn't make a room long enough for the final staircase, so it warps Nigel between two shorter paths; the two parts are
    # two pieces on the map): its tiles not joined to its doors are map room
    # PIECE + room (PIECE_OF), placed by itself; the ends of lines and the marks there are moved to it; "link": a line between the two)
    split = {r["id"]: r["split"] for r in json.load(open(mr, encoding="utf-8"))["rooms"] if "split" in r}
    work = [r for r in sorted(out) if regs[r]]
    inp = os.path.join(out_dir, "pix.in")
    with open(inp, "wb") as f:
        array("i", [len(work)]).tofile(f)
        for i_, room in enumerate(work):
            note("Map 1 of 3: reading room %d" % room, i_, len(work))
            pic = drawn_as.get(room, room)
            hm = get_hm(pic) or get_hm(room) or {}
            reg = [c for c in regs[room] if c in hm] if pic != room else regs[room]
            try:
                g, _, pa, pb, getpal = romrender.rom_planes(rom, pic, lit=True)   # (lit: a dark room as the lantern lights it, LabrynthLitPal: a room that needs the lantern is blacked out without it; the map uses the lit version)
            except Exception:
                pa = None
            a = array("i", [room, 1 if pa is not None else 0, len(reg)])
            for x, y in reg:
                a.extend((x, y))
            a.append(len(hm))
            for (x, y), v in hm.items():
                a.extend((x, y, v))
            tiles = b""
            if pa is not None:
                ks = list(pa.t) + list(pb.t)
                tc0, tr0 = min(k[0] for k in ks), min(k[1] for k in ks)
                w, h = max(k[0] for k in ks) - tc0 + 1, max(k[1] for k in ks) - tr0 + 1
                a.extend((tc0, tr0, w, h))
                for pl in (pa, pb):
                    grid = array("i", [-1]) * (w * h)
                    for (tc, tr), t in pl.t.items():
                        grid[(tr - tr0) * w + tc - tc0] = t[0] | t[1] << 11 | t[2] << 13 | t[3] << 14 | t[4] << 15
                    a.extend(grid)
                for c in range(16):
                    try:
                        rgb = getpal(0, c) if c else (0, 0, 0)
                    except IndexError:
                        rgb = (0, 0, 0)
                    a.extend(rgb)
                tiles = bytes(g["tiles"])
                a.append(len(tiles))
            a.tofile(f)
            if pa is not None:
                f.write(tiles + bytes(-len(tiles) % 4))
        array("i", [-1]).tofile(f)
    note("Map 1 of 3: the rooms' tiles", force=True)
    sys.path.insert(0, HERE)
    import isomap_cc
    tool = isomap_cc.build_tool("isomap_pix", out_dir)
    res = os.path.join(out_dir, "pix.txt")
    r = subprocess.run(tool + [inp, os.path.join(out_dir, "tiles.bin"), os.path.join(out_dir, "sides.bin"), os.path.join(out_dir, "fg.bin"), res])
    if r.returncode:
        sys.exit("isomap_export: isomap_pix failed (%d)" % r.returncode)
    os.remove(inp)
    ntiles = 0
    nall, nreg = [0], [0]
    kept = {}
    cur = None
    for line in open(res):
        p = line.split()
        if p[0] == "R":
            cur = kept.setdefault(int(p[1]), [])
        else:
            cur.append([int(v) for v in p])
    os.remove(res)
    pieces = {}   # (room -> its piece's cells)
    for room in work:
        tiles = kept.get(room, [])
        nall[0] += len(tiles); nreg[0] += len(regs[room]); ntiles += len(tiles)
        if room in split:   # (the piece: the tiles of its region not joined to its doors)
            own, q = set(), [(x, y) for x, y, _ in X["doors"].get(room, ()) if (x, y) in set(regs[room])]
            reg = set(regs[room]); own.update(q)
            while q:
                x, y = q.pop()
                for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if n in reg and n not in own:
                        own.add(n); q.append(n)
            other = reg - own   # (a tile kept beside the walkable ones (a wall): the part whose walkable tile is nearest)
            def near(c, s):
                return min(max(abs(c[0] - x), abs(c[1] - y)) for x, y in s) if s else 1 << 30
            pc = [tl for tl in tiles if (tl[0], tl[1]) in other or ((tl[0], tl[1]) not in own and near(tl, other) < near(tl, own))]
            assert pc and len(pc) < len(tiles), "isomap_export: split room %d: no piece apart from its doors" % room
            pieces[room] = {(tl[0], tl[1]) for tl in pc}
            tiles = [tl for tl in tiles if (tl[0], tl[1]) not in pieces[room]]
            rooms.append(dict(id=PIECE + room, floor=out[room].get("floor", 0), ramp=int(room in ramps), cx0=out[room]["x0"], cy0=out[room]["y0"], tiles=pc, piece_of=room))
        rooms.append(dict(id=room, floor=out[room].get("floor", 0), ramp=int(room in ramps), cx0=out[room]["x0"], cy0=out[room]["y0"], tiles=tiles))
    print("isomap_export: %d tiles, %d of them walkable from the doors" % (nall[0], nreg[0]))
    have = {r["id"] for r in rooms}
    for c in X["conns"]:
        if c["r1"] not in have or c["r2"] not in have:
            continue
        e1, e2 = (c["r1"], c["x1"], c["y1"], c["r2"]), (c["r2"], c["x2"], c["y2"], c["r1"])
        hm1, hm2 = get_hm(c["r1"]) or {}, get_hm(c["r2"]) or {}
        if is_warp(c):
            kind = "warp"
            if any(d["kind"] == "warp" and d["a"][0] == c["r1"] and d["b"][0] == c["r2"] and abs(d["a"][1] - c["x1"]) + abs(d["a"][2] - c["y1"]) == 1
                   and abs(d["b"][1] - c["x2"]) + abs(d["b"][2] - c["y2"]) == 1 for d in conns):
                continue   # (one warp the ROM lists twice, one tile apart at both ends: 171 ~ 637, 172 ~ 404 / 410 / 422, 305 ~ 334:
                           # drawn once, not as double warps to the same place)
        elif c["addr"] == X["fall_table"]:
            kind = "drop"
        elif c["addr"] == X["ladder_rec"]:
            kind = "ladder"
        elif (hm1.get((c["x1"], c["y1"]), 0) & 0x3F) == STAIRS or (hm2.get((c["x2"], c["y2"]), 0) & 0x3F) == STAIRS:
            kind = "stairs"
        else:
            kind = "door"
        conns.append(dict(a=[c["r1"], c["x1"], c["y1"]], b=[c["r2"], c["x2"], c["y2"]], kind=kind,
                          sa=side.get(e1), sb=side.get(e2), ua=updown.get(e1, 0), ub=updown.get(e2, 0)))
    # Scripted warps (data/ap_locks.json "script_warps": a scene that takes Nigel to another room, no ROM record;
    # Mir's treasure room 781 -> 475: drawn like a normal warp, just one way): a warp line, "oneway" (drawn as a drop's
    # stripes, from a to b); no sides, so no warp grid; the layout treats it as any warp (no glue: a drop might
    # 'glue' rooms together during layout generation)
    # Elevators (not drawn as one-way): a drop that is an elevator in the logic's export
    # (build/ap/rooms.json "er": elevator_top / elevator_bottom, by src/archipelago/ap_export.py, data/ap_locks.json er_groups by
    # hand included: taken directly from the AP lock/room list, which has manual edits): both ways, "twoway" (drawn as a plain line)
    two = ap_twoway()
    for c in conns:
        if c["kind"] == "drop" and frozenset((tuple(c["a"]), tuple(c["b"]))) in two:
            c["twoway"] = 1
    print("isomap_export: %d elevators (both ways)" % sum(1 for c in conns if c.get("twoway")))
    zfix = []   # (exit_marks with a height: [room, x, y, z in tile units])
    for f in (os.path.join(HERE, "ap_locks.json"), os.path.join(HERE, "..", "..", "data", "ap_locks.json")):
        if os.path.isfile(f):
            for sw in json.load(open(f, encoding="utf-8")).get("script_warps", []):
                if sw["from"][0] in have and sw["to"][0] in have:
                    conns.append(dict(a=list(sw["from"]), b=list(sw["to"]), kind="warp", oneway=1, sa=None, sb=None, ua=-1, ub=0))
            # (exit_marks, 51's hole: it changes where the exit is drawn on the map and minimap too, and the glued room locations
            # follow the moved end, not the old one): the end is that cell for the layout and the drawing; "oa" / "ob" keep the ROM's cell (isomap_seed matches
            # the seed's records and falls by it)
            for m_ in json.load(open(f, encoding="utf-8")).get("exit_marks", []):
                for c in conns:
                    for e in ("a", "b"):
                        if m_.get("to") is not None and c["b" if e == "a" else "a"][0] != m_["to"]:
                            continue   # ("to": only the exit to that room; 811's 27,27 is the drop from 810 and the one to 812)
                        if c[e] == list(m_["exit"]):
                            c["o" + e] = c[e]
                            c[e] = [c[e][0]] + list(m_["at"][:2])
                if len(m_["at"]) > 2:   # ("at": [x, y, z]: its height by hand, z in height steps (2 tile units each);
                    # 192's exit to 196 at X 22, Y 32, Z 0: 192's picture
                    # (with its water) has the waterfall's wall there: isomap_draw.c zfix, the map's and F5's marks)
                    zfix.append([m_["exit"][0], m_["at"][0], m_["at"][1], 2 * m_["at"][2]])
            for m_ in json.load(open(f, encoding="utf-8")).get("mark_front", []):   # (a check's mark drawn over every tile, at its
                # own height: z 1000 + its height in a zfix entry (isomap_draw.c ZFRONT); 560's chest: fully
                # visible on F5, the map and the minimap, not floating)
                zfix.append([m_["room"], m_["at"][0], m_["at"][1], 1000 + (2 * m_["at"][2] if len(m_["at"]) > 2 else -1)])
            break
    for c in conns:   # (an end in a piece: the piece's)
        for e in ("a", "b"):
            if c[e][0] in pieces and (c[e][1], c[e][2]) in pieces[c[e][0]]:
                c[e] = [PIECE + c[e][0]] + c[e][1:]
    for z in zfix:
        if z[0] in pieces and (z[1], z[2]) in pieces[z[0]]:
            z[0] += PIECE
    for room, cells in pieces.items():   # (the line between the two pieces: the hidden warp's ends, "link")
        (ax, ay), (bx, by) = split[room]["link"]
        assert (bx, by) in cells and (ax, ay) not in cells, "data/map_rooms.json: %d split link: first end on the room, second on the piece" % room
        conns.append(dict(a=[room, ax, ay], b=[PIECE + room, bx, by], kind="warp", sa=None, sb=None, ua=0, ub=0, link=1))
    print("isomap_export: %d rooms in two pieces (%s)" % (len(pieces), ", ".join("%d / %d" % (r, PIECE + r) for r in sorted(pieces))))
    json.dump(dict(tile_w=TW, tile_h=TH, rooms=rooms, conns=conns, zfix=zfix), open(os.path.join(out_dir, "rooms.json"), "w"), separators=(",", ":"))
    print("isomap_export: %d rooms, %d tiles, %d connections -> %s" % (len(rooms), ntiles, len(conns), out_dir))


if __name__ == "__main__":
    main()
