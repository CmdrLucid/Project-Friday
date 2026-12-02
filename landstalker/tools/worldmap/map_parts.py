"""The map's parts (the overworld map apart from the dungeon maps: several maps):
the overworld, each dungeon and each town of data/dungeons.json as its own map.

usage: map_parts.py ROM ROOMS_JSON [--render N [--part NAME]]
  ROOMS_JSON: isomap_export.py's rooms.json (e.g. build/data/map/work/rooms.json)
  --render N: every part's scene (its rooms at their hand places, isomap_scene.py; into build/iso/parts/<part>/) drawn as
              build/iso/maps/I<N>_<part>_a8.png (needs build/iso/isomap_render.exe); --part NAME: that one instead of the overworld (all: every part)
- Every map's input (part_input) also shows the first room behind each of its ways out (the overworld: only dungeon rooms).

- A dungeon: every room reached from its start rooms, never out through an entrance: a start room's connection to a room with
  another tileset (room table $0A0A00, entry byte 4 & $1F), a pair of its "entrances", or a warp to a room with another tileset
  (781's warp out of Mir's Tower); never into another dungeon's start room.
- A town: its "main" rooms (on the overworld too) and every group of the remaining rooms that touches only those main rooms.
- A group of the remaining rooms that touches only one dungeon joins that dungeon.
- The overworld: everything else, with every town's main rooms.
"""
import collections, json, os, re, subprocess, sys, time, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")


def data_path(name):
    p = os.path.join(HERE, name)
    return p if os.path.isfile(p) else os.path.join(REPO, "data", name)


def slug(name):
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")   # (digits kept)


def parts_root():
    return os.path.join(REPO, "build", "iso", "parts")


def normal_places(maps):
    """the game's maps' room places as the editor on 8765 shows them: {map slug: {room: [X, Y]}} (its layout in build/iso/parts, floor
    shift folded in, with data/map_<map>.json over it; a variant room its map does not show at its main room's place)"""
    try:
        var = {r["id"]: r["variant_of"] for r in json.load(open(data_path("map_rooms.json"), encoding="utf-8"))["rooms"] if r.get("variant_of")}
    except (FileNotFoundError, KeyError):
        var = {}
    out = {}
    for name, k, root, rs in maps:
        sl = slug(name)
        f = os.path.join(REPO, "build", "iso", "parts", sl, "layout.scene.txt")
        if not os.path.isfile(f):
            continue
        pos = folded_pos(read_scene(f))
        try:
            pos.update({int(a): v for a, v in json.load(open(os.path.join(REPO, "data", "map_%s.json" % sl), encoding="utf-8"))["rooms"].items()})
        except FileNotFoundError:
            pass
        for r, m in var.items():
            if r not in pos and m in pos:
                pos[r] = list(pos[m])
        out[sl] = (k, pos)
    return out


def split(rom, rooms):
    """-> [(name, kind, root, sorted rooms)], kind "overworld" / "dungeon" / "town"; the overworld first"""
    t = int.from_bytes(rom[0x0A0A00:0x0A0A04], "big")
    ids = [r["id"] for r in rooms["rooms"]]
    ts = {i: rom[t + 8 * i + 4] & 0x1F for i in ids}
    adj, kind = collections.defaultdict(set), {}
    for c in rooms["conns"]:
        a, b = c["a"][0], c["b"][0]
        if a != b:
            adj[a].add(b); adj[b].add(a)
            kind[(a, b)] = kind[(b, a)] = c["kind"]
    cfg = json.load(open(data_path("dungeons.json"), encoding="utf-8"))
    dg = [g for g in cfg["dungeons"] if not g.get("overworld")]   # ("overworld": true: a dungeon tried on the overworld map, its own map
    # off; e.g. King Nole's Cave tried on the overworld)
    towns = [tw for tw in cfg.get("towns", []) if not tw.get("overworld")]   # ("overworld": true: a town tried on the overworld map,
    # its own map off; e.g. Tibor, revertible)
    starts = {s for g in dg for s in g["start"]}
    own = {}
    for g in dg:
        extra = {tuple(p) for p in g.get("entrances", [])}
        seen, todo = set(g["start"]), list(g["start"])
        while todo:
            r = todo.pop()
            for n in adj[r]:
                if n in seen or (n in starts and n not in g["start"]):
                    continue
                if r in g["start"] and ts[n] != ts[r]:
                    continue
                if (r, n) in extra or (n, r) in extra:
                    continue
                if kind.get((r, n)) == "warp" and ts[n] != ts[r]:
                    continue
                seen.add(n); todo.append(n)
        for r in seen:
            if r in own:
                print("map_parts: room %d in %s and %s" % (r, own[r], g["name"]))
            own.setdefault(r, g["name"])
    for g in dg:   # ("join": rooms of the dungeon's map besides those it reaches, e.g. Kazalt joins King Nole's Labyrinth)
        for r in g.get("join", []):
            own[r] = g["name"]
    main = {r: tw["name"] for tw in towns for r in tw["main"]}
    town_of = {r: tw["name"] for tw in towns for r in tw.get("join", []) if r not in own}   # (a town's "join": on its map only,
    # e.g. Mercator's rest rooms)
    rest = [i for i in ids if i not in own and i not in main and i not in town_of]
    rset, seen = set(rest), set()
    for s in rest:
        if s in seen:
            continue
        comp, todo, touch = {s}, [s], set()
        seen.add(s)
        while todo:
            r = todo.pop()
            for n in adj[r]:
                if n in main:
                    touch.add(("town", main[n]))
                elif n in town_of:
                    touch.add(("town", town_of[n]))
                elif n in own:
                    touch.add(("dungeon", own[n]))
                elif n in rset and n not in seen:
                    seen.add(n); comp.add(n); todo.append(n)
        if len(touch) == 1:
            k, name = next(iter(touch))
            for r in comp:
                (town_of if k == "town" else own)[r] = name
    # (an area of overworld rooms that the overworld around Massan 592 reaches only through a dungeon leaves the overworld,
    #  e.g. Kazalt 737 / 739 / 173, behind KN Cave's teleporter, stood off to the side: its town's map takes it (its main rooms
    #  there already), else the one dungeon it touches)
    ow = {i for i in ids if i not in own and i not in town_of}
    oadj = collections.defaultdict(set)
    for a in ow:
        oadj[a] = adj[a] & ow
    seen = set()
    for s in sorted(ow, key=lambda r: r != 592):
        if s in seen:
            continue
        comp, todo = {s}, [s]
        seen.add(s)
        while todo:
            for n in oadj[todo.pop()]:
                if n not in seen:
                    seen.add(n); comp.add(n); todo.append(n)
        if 592 in comp:
            continue
        tw = {main[r] for r in comp if r in main}
        dn = {own[n] for r in comp for n in adj[r] if n in own}
        if len(tw) == 1:
            name = next(iter(tw))
            for r in comp:
                if r not in main:
                    town_of[r] = name
                town_of.setdefault(-r - 1, name)   # (its main rooms: off the overworld, marked below)
        elif len(dn) == 1:
            for r in comp:
                own[r] = next(iter(dn))
    off = {-k - 1 for k in town_of if k < 0}
    for k in [k for k in town_of if k < 0]:
        del town_of[k]
    parts = [("Overworld", "overworld", 592, sorted(i for i in ids if i not in own and i not in town_of and i not in off))]
    for g in dg:
        parts.append((g["name"], "dungeon", g["start"][0], sorted(r for r, n in own.items() if n == g["name"])))
    for tw in towns:
        parts.append((tw["name"], "town", tw["main"][0], sorted(set(tw["main"]) | {r for r, n in town_of.items() if n == tw["name"]})))
    return parts


def part_input(rooms, parts, part, src_dir, out_dir, pics=True):
    """a part's own layout input in out_dir (rooms.json, tiles.bin, sides.bin, fg.bin: its rooms' pictures only): the part's rooms and
    the first room behind each of its ways out, the connections from the part to those (none between two of those):
    - the overworld: every dungeon room an overworld room leads into (for Verla Mines each exit's connecting
      room shows), not a town's houses (on the town's map; the overworld's own rooms and connections unchanged);
    - a town: every room outside it one of its rooms leads to (one room for each connection to another
      map);
    - a dungeon: every room outside it one of its rooms leads to (the first connecting room of each
      connection)"""
    ow = set(part[3])
    dun = {r for p in parts if p[1] == "dungeon" for r in p[3]}
    # (the overworld: a town's room behind a way out that is not one of that town's main rooms (e.g. the
    #  connection from 645 in the overworld: 645 - 638, Mercator's 645 no main room any more); a main room's houses stay off)
    tmain = {r: p[0] for p in parts if p[1] == "town" for r in p[3]}
    mains = {r for tw in json.load(open(data_path("dungeons.json"), encoding="utf-8")).get("towns", []) if not tw.get("overworld") for r in tw["main"]}
    outside = {r for tw in json.load(open(data_path("dungeons.json"), encoding="utf-8")).get("towns", []) if tw["name"] == part[0]
               for r in tw.get("outside", [])}   # (a town's "outside": overworld rooms its map never shows, e.g. Mercator's warp
    # tree 539: outside already, not on the Mercator map)
    gate = set()
    for c in rooms["conns"]:
        a, b = c["a"][0], c["b"][0]
        for x, y in ((a, b), (b, a)):
            if y in outside:
                continue
            if x in ow and y not in ow and (part[1] != "overworld" or y in dun or (y in tmain and x not in mains)):
                gate.add(y)
    show = ow | gate
    os.makedirs(out_dir, exist_ok=True)
    TB, FB = 32 * 16 * 3, 64
    if not pics:   # (the game's build: the layout only, it reads rooms.json; the pictures are map.bin's)
        keep = [r for r in rooms["rooms"] if r["id"] in show]
        conns = [c for c in rooms["conns"] if c["a"][0] in show and c["b"][0] in show and (c["a"][0] in ow or c["b"][0] in ow)]
        json.dump(dict(rooms, rooms=keep, conns=conns, zfix=[z for z in rooms.get("zfix", []) if z[0] in show]), open(os.path.join(out_dir, "rooms.json"), "w"))
        return os.path.join(out_dir, "rooms.json")
    fi = {n: open(os.path.join(src_dir, n), "rb") for n in ("tiles.bin", "sides.bin", "fg.bin")}
    fo = {n: open(os.path.join(out_dir, n), "wb") for n in fi}
    keep, t0, s0 = [], 0, 0
    for r in rooms["rooms"]:
        nt, ns = len(r["tiles"]), sum(16 * 16 * (t[5] + t[6]) * 3 for t in r["tiles"])
        if r["id"] in show:
            keep.append(r)
            for n, off, size in (("tiles.bin", t0 * TB, nt * TB), ("sides.bin", s0, ns), ("fg.bin", t0 * FB, nt * FB)):
                fi[n].seek(off); fo[n].write(fi[n].read(size))
        t0 += nt; s0 += ns
    for f in list(fi.values()) + list(fo.values()):
        f.close()
    conns = [c for c in rooms["conns"] if c["a"][0] in show and c["b"][0] in show and (c["a"][0] in ow or c["b"][0] in ow)]
    out = dict(rooms, rooms=keep, conns=conns, zfix=[z for z in rooms.get("zfix", []) if z[0] in show])
    print("map_parts: %s: %d rooms and %d rooms it leads into (%s), %d connections" % (
        part[0], len(ow), len(gate), " ".join(map(str, sorted(gate))), len(conns)))
    json.dump(out, open(os.path.join(out_dir, "rooms.json"), "w"))
    return os.path.join(out_dir, "rooms.json")


HAND = os.path.join(REPO, "data", "map_overworld.json")


def hand_path(part):
    """a map's hand-set places (src/map/map_editor.py, its map dropdown): data/map_overworld.json, every other map data/map_<its slug>.json (only once something on it was moved)"""
    n = "map_%s.json" % slug(part)
    return os.path.join(HERE, n) if os.path.isfile(os.path.join(HERE, n)) else os.path.join(REPO, "data", n)   # (the game's build: staged
    # next to us in tools/ by src/run_friday.py; the editor runs from src/map/ and writes data/)


def use_part(part):
    """the map the hand-set functions below read and write"""
    global HAND
    HAND = hand_path(part)


def read_scene(path):
    """layout.scene.txt -> dict(rooms=[[fields...]], tiles={room: [(x, y, z), ...]}, conns=[[fields]], jogs, groups={g: t}, rest=[lines])
    (the order of R / T lines kept: the renderer's tile indices go by it)"""
    sc = dict(head=None, rooms=[], tiles={}, rlines=[], conns=[], jogs=[], groups={}, rest=[])
    cur = None
    for line in open(path):
        p = line.split()
        if not p:
            continue
        if p[0] == "S":
            sc["head"] = line
        elif p[0] == "R":
            cur = [int(v) for v in p[1:]]
            sc["rooms"].append(cur); sc["tiles"][cur[0]] = []; sc["rlines"].append([])
        elif p[0] == "T":
            sc["tiles"][cur[0]].append(tuple(int(v) for v in p[1:4])); sc["rlines"][-1].append(line)
        elif p[0] == "C":
            sc["conns"].append([int(v) for v in p[1:]])
        elif p[0] == "J":
            sc["jogs"].append([int(v) for v in p[1:]])
        elif p[0] == "G":
            sc["groups"][int(p[1])] = int(p[2])
        else:
            sc["rest"].append(line)
    return sc


def folded_pos(sc):
    """each room's place with its floor group's shift folded in (screen x by X - Y, y by X + Y + 2 t: the same place with t 0)"""
    return {r[0]: [r[2] + sc["groups"].get(r[12], 0), r[3] + sc["groups"].get(r[12], 0)] for r in sc["rooms"]}


def load_hand():
    try:
        return {int(k): v for k, v in json.load(open(HAND, encoding="utf-8"))["rooms"].items()}
    except FileNotFoundError:
        return {}


def load_groups():
    """the editor's locked groups (rooms that move as one; only the editor reads them)"""
    try:
        return json.load(open(HAND, encoding="utf-8")).get("groups", [])
    except FileNotFoundError:
        return []


def load_stair_drops():
    """stairs or doors drawn as a stair line (straight between floors, as a drop or a ladder) instead of a floor line: their line_keys
    (stairs toggled in the editor so their lines act like drops / elevators or normal doors; doors too can be drawn as drops)"""
    try:
        return list(json.load(open(HAND, encoding="utf-8")).get("stair_drops", []))
    except FileNotFoundError:
        return []


def _save_key(name, value):
    """one entry of the map's file set (the rest kept)"""
    try:
        d = json.load(open(HAND, encoding="utf-8"))
    except FileNotFoundError:
        d = {"rooms": {}}
    d[name] = value
    os.makedirs(os.path.dirname(HAND), exist_ok=True)
    open(HAND, "w", encoding="utf-8", newline="\n").write(json.dumps(d, indent=1) + "\n")


def save_stair_drops(keys):
    _save_key("stair_drops", sorted(set(keys)))


def load_warp_lines():
    """lines drawn as a warp (a dashed arc, as the warp trees') whatever they are (e.g. KN Labyrinth's drop loop 418 - 419 -
    420): their line_keys"""
    try:
        return list(json.load(open(HAND, encoding="utf-8")).get("warp_lines", []))
    except FileNotFoundError:
        return []


def save_warp_lines(keys):
    _save_key("warp_lines", sorted(set(keys)))


def load_ends():
    """lines whose ends were moved by hand to another tile of their exit (one of its other
    acceptable exit tiles): line_key -> [[ax, ay], [bx, by]], the scene cells used instead of the layout's"""
    try:
        return dict(json.load(open(HAND, encoding="utf-8")).get("ends", {}))
    except FileNotFoundError:
        return {}


def save_ends(ends):
    _save_key("ends", {k: ends[k] for k in sorted(ends)})


END_MAX = 16   # (the most tiles one exit offers)


def end_options(c, tiles):
    """a scene line's choices of cells, for each end on its own (one button per
    exit on the line, also for drops) -> ([(ax, ay), ...], [(bx, by), ...]), the layout's own first. An end's exit tiles: the tile at the line's end, or
    the first tile next to it, with a floor type (a door's 01 - 04 one past the line's cell, a hole's 07 under it), and every tile of
    that type joined to it (a door 2 wide, a hole of 4); the cell moves as far as the tile does. tiles: room -> {(x, y): rooms.json row}"""
    def cells(room, x, y):
        t = tiles.get(room, {})
        e = (x, y) if t.get((x, y)) and t[(x, y)][3] else next(((x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                                                              if t.get((x + dx, y + dy)) and t[(x + dx, y + dy)][3]), None)
        if e is None:
            return [(x, y)]
        ty, seen, todo = t[e][3], {e}, [e]
        while todo and len(seen) < END_MAX:
            px, py = todo.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (px + dx, py + dy)
                if n not in seen and t.get(n) and t[n][3] == ty:
                    seen.add(n); todo.append(n)
        return [(x, y)] + sorted({(x + s[0] - e[0], y + s[1] - e[1]) for s in seen} - {(x, y)})
    return cells(c[3], c[4], c[5]), cells(c[6], c[7], c[8])


def load_above():
    """the hand-set drawing order: [[a, b], ...], room a drawn over room b (e.g. 493 drawn above 544)"""
    try:
        return json.load(open(HAND, encoding="utf-8")).get("above", [])
    except FileNotFoundError:
        return []


def layers(above):
    """room -> layer: each "above" pair's first room one layer over its second (0 when in none)"""
    lay = {}
    for _ in range(len(above) + 1):
        for a, b in above:
            if lay.get(a, 0) <= lay.get(b, 0):
                lay[a] = lay.get(b, 0) + 1
    return lay


def save_hand(pos, groups=None, lines=None):
    if groups is None:
        groups = load_groups()
    d = {"_about": "This map's room places (data/map_<map>.json: one map of src/map/map_parts.py, the overworld map_overworld.json), set by hand "
                   "(by picture: src/map/map_editor.py). Room id -> [X, Y]: world tiles of the room's tile 0,0 "
                   "(screen x = (X - Y) * tile width / 2, y = (X + Y) * tile height / 2, no floor shift). A room not here keeps the automatic "
                   "layout's place. The lines are routed from these by src/map/map_parts.py hand_scene: straight where both doors line up, "
                   "else bent half way.",
         "groups_about": "Rooms locked together in the editor: a click on one selects "
                         "them all and they move as one; the editor's Lock / Split. Nothing else reads them.",
         "groups": [sorted(g) for g in groups if len(g) > 1],
         "above_about": "[a, b]: room a drawn over room b where they overlap on screen (e.g. 493 above 544): a is "
                        "drawn after every room of its floor (the scene's P lines, isomap_draw.c room_layer), in the editor too.",
         "above": load_above(),
         "stair_drops_about": "Stairs and doors drawn as a stair line (straight between floors, as a drop or a ladder) instead of a floor line "
                              "(stairs toggled in the editor so their lines act like drops / elevators): their line keys.",
         "stair_drops": load_stair_drops(),
         "warp_lines_about": "Lines drawn as a warp (a dashed arc) whatever they are (e.g. KN Labyrinth's drop loop 418 - "
                             "419 - 420): their line keys.",
         "warp_lines": load_warp_lines(),
         "ends_about": "Lines whose ends were moved by hand to another tile of their exit: line key -> [[ax, ay], "
                       "[bx, by]], the cells used instead of the layout's.",
         "ends": load_ends(),   # (kept on every save: before 2026-11-20 a room move dropped them)
         "lines_about": "Bends set by hand in the editor: a floor line "
                        "\"ra,ax,ay-rb,bx,by\" (its two ends' rooms and cells) -> where its middle segment lies, in world tiles along the "
                        "line's axis (X for a door facing along X, else Y; floor shift folded in). Any other line: straight where both "
                        "doors line up, else bent half way.",
         "lines": lines if lines is not None else load_lines(),
         "rooms": {str(k): pos[k] for k in sorted(pos)}}
    s = json.dumps(d, indent=1)
    s = re.sub(r"\[\n\s+(-?\d+),\n\s+(-?\d+)\n\s+\]", r"[\1, \2]", s)
    s = re.sub(r"\[\n\s+((?:-?\d+,\n\s+)*-?\d+)\n\s+\]", lambda m: "[" + re.sub(r",\s+", ", ", m.group(1)) + "]", s)
    open(HAND, "w", encoding="utf-8", newline="\n").write(s + "\n")


def door_xy(pos, tiles, room, x, y, zfix):
    """a door's point in world tiles as the renderer draws it (door_point less tile_lift: z / 2 tiles toward -X, -Y)"""
    z = zfix.get((room, x, y))
    if z is None:
        z = next((t[2] for t in tiles[room] if t[0] == x and t[1] == y), 0)
    return pos[room][0] + x + 0.5 - z / 2.0, pos[room][1] + y + 0.5 - z / 2.0


def exit_alts(rooms_json):
    """a wide exit's cells: (room, other room, kind) -> the cells of every ROM record of that way at the room's end (two side by side,
    e.g. 794's stairs to 789 at 19,26 and 19,28; the layout draws them as one line from between them, 19,27)"""
    alts = collections.defaultdict(set)
    for c in json.load(open(rooms_json, encoding="utf-8"))["conns"]:
        a, b = c["a"], c["b"]
        alts[(a[0], b[0], c["kind"])].add((a[1], a[2]))
        alts[(b[0], a[0], c["kind"])].add((b[1], b[2]))
    return alts


def alt_ends(conns, alts):
    """scene line k -> (its end a's cells, its end b's cells), the scene's own cell first: only for a line the layout made from two or
    more ROM records side by side (one scene line for them, src/map/isomap_scene.py merge_twins), each record's cell moved as the
    line's cell was (the door's step: one past a door tile; the middle of the records = the line's cell); not two lines of their own
    (794's two doors to 792), which keep their cells"""
    n = collections.Counter()
    for c in conns:
        n[(c[3], c[6], c[0])] += 1
        n[(c[6], c[3], c[0])] += 1
    out = {}
    for k, c in enumerate(conns):
        kind = KINDS[c[0]] if 0 <= c[0] < len(KINDS) else None
        ends = []
        for room, x, y, other in ((c[3], c[4], c[5], c[6]), (c[6], c[7], c[8], c[3])):
            rec = sorted(alts.get((room, other, kind), set()))
            if len(rec) < 2 or n[(room, other, c[0])] > 1:
                ends.append([(x, y)])
                continue
            mx, my = sum(r[0] for r in rec) / len(rec), sum(r[1] for r in rec) / len(rec)
            if mx != int(mx) or my != int(my):   # (an even count side by side: the record nearest the line's cell is the line's cell)
                mx, my = min(rec, key=lambda r: (abs(r[0] - x) + abs(r[1] - y), r))
            cs = [(x, y)] + [(int(x + r[0] - mx), int(y + r[1] - my)) for r in rec]
            ends.append(list(dict.fromkeys(cs)))
        if len(ends[0]) > 1 or len(ends[1]) > 1:
            out[k] = ends
    return out


KINDS = ["door", "stairs", "drop", "ladder", "warp"]   # (isomap_draw.c K_DOOR ..: the scene's kind numbers)


def line_path(c, pos, tiles, zfix):
    """a floor line's points in world tiles as drawn: straight, or out along its axis to the bend (mid + 0.5), across, in"""
    A = door_xy(pos, tiles, c[3], c[4], c[5], zfix)
    B = door_xy(pos, tiles, c[6], c[7], c[8], zfix)
    if c[1] == 0:
        return [A, B]
    m = c[10] + 0.5
    return [A, (m, A[1]), (m, B[1]), B] if c[2] in (0, 1) else [A, (A[0], m), (B[0], m), B]


def overlaps(p, q):
    """how many pieces of the two paths run on top of each other (on the same row or column, over some length)"""
    n = 0
    for (a, b) in zip(p, p[1:]):
        for (c, d) in zip(q, q[1:]):
            for ax in (0, 1):   # (both along X: the same Y; both along Y: the same X)
                o = 1 - ax
                if abs(a[o] - b[o]) < 1e-6 and abs(c[o] - d[o]) < 1e-6 and abs(a[o] - c[o]) < 1e-6:
                    lo, hi = max(min(a[ax], b[ax]), min(c[ax], d[ax])), min(max(a[ax], b[ax]), max(c[ax], d[ax]))
                    if hi - lo > 1e-6:
                        n += 1
    return n


def line_key(c):
    """a line's name in data/map_overworld.json "lines": its two ends, "ra,ax,ay-rb,bx,by" (the scene's cells)"""
    return "%d,%d,%d-%d,%d,%d" % (c[3], c[4], c[5], c[6], c[7], c[8])


def load_lines():
    """the hand-set bends: line_key -> the bend's middle segment, in world tiles (floor shift folded in, as the room places)"""
    try:
        return json.load(open(HAND, encoding="utf-8")).get("lines", {})
    except FileNotFoundError:
        return {}


def side_line(c, hm, pos, tiles, zfix, tsh):
    """a line dragged sideways by hand (a corner line too; a full line keeps its length, from the entrance
    it goes 2 tiles out and then turns): out of each door SIDE_OUT tiles the way it faces,
    across to the row set by hand (world tiles, floor shift folded in), along it -> (mid, mid2, row) of the scene's two-jog line (J);
    hm {"row": n, "m1": .., "m2": ..}: m1 / m2 the two pieces across, where dragged by hand (dragging one
    never resets the other), else SIDE_OUT tiles out of their doors"""
    A = door_xy(pos, tiles, c[3], c[4], c[5], zfix)
    B = door_xy(pos, tiles, c[6], c[7], c[8], zfix)
    i, sg = (0 if c[2] in (0, 1) else 1), (1 if c[2] in (0, 2) else -1)
    t = tsh.get(c[3], 0)
    m1 = int(hm["m1"]) - t if hm.get("m1") is not None else int(round(A[i] + SIDE_OUT * sg - 0.5))
    m2 = int(hm["m2"]) - t if hm.get("m2") is not None else int(round(B[i] - SIDE_OUT * sg - 0.5))
    return m1, m2, int(hm["row"]) - t


SIDE_OUT = 2


def route(sc, pos, moved, lines=None, tsh=None, alts=None):
    """the floor lines (mode 0 / 1) of a moved room again for these places: straight (mode 0) where both doors line up along the line's
    axis, else bent (mode 1) half way between them; a line between two rooms not moved keeps the layout's way (its bend and jogs, the
    floor shift folded in) -> conns, jogs, bent lines routed again"""
    zfix = {}
    for l in sc["rest"]:
        p = l.split()
        if p[0] == "Z":
            zfix[(int(p[1]), int(p[2]), int(p[3]))] = int(p[4])
    out, nb, hand_bent, side = [], 0, set(), {}
    lines, tsh = lines or {}, tsh or {}
    drops, ends, warps = set(load_stair_drops()), load_ends(), set(load_warp_lines())
    for k, c in enumerate(sc["conns"]):
        kind, mode, axis, ra, ax, ay, rb, bx, by, ow, mid = c[:11]
        key = line_key(c)
        en = ends.get(key)
        if en:   # (its ends on other tiles of their exits, by hand: load_ends; routed again, no jog kept)
            (ax, ay), (bx, by) = en
            c = [kind, mode, axis, ra, ax, ay, rb, bx, by] + list(c[9:])
            hand_bent.add(k)
        if key in warps and kind != 4:   # (drawn as a warp, load_warp_lines)
            out.append([kind, 3, -1, ra, ax, ay, rb, bx, by, ow, 0] + c[11:])
            hand_bent.add(k)
            continue
        if kind in (0, 1) and key in drops:   # (stairs or a door drawn as a stair line, load_stair_drops)
            out.append([kind, 2, axis, ra, ax, ay, rb, bx, by, ow, 0] + c[11:])
            hand_bent.add(k)   # (no jog of its floor line kept)
            continue
        hm = lines.get(key)
        if isinstance(hm, dict) and mode in (0, 1) and axis >= 0 and ra in pos and rb in pos:   # (dragged sideways: two jogs)
            mid, m2, row = side_line(c, hm, pos, sc["tiles"], zfix, tsh)
            mode = 1
            side[k] = [k, m2, row]
            hand_bent.add(k)
        elif hm is not None and not isinstance(hm, dict) and mode in (0, 1) and ra in pos and rb in pos:   # (a bend set by hand in the
            # editor: its middle segment at that place, the floor shift of
            # end a taken out)
            mode, mid = 1, int(hm) - tsh.get(ra, 0)
            hand_bent.add(k)
        elif ra not in moved and rb not in moved and not en:
            pass
        elif mode in (0, 1) and ra in pos and rb in pos:
            xa, ya = door_xy(pos, sc["tiles"], ra, ax, ay, zfix)
            xb, yb = door_xy(pos, sc["tiles"], rb, bx, by, zfix)
            along_x = axis in (0, 1)
            if (abs(ya - yb) if along_x else abs(xa - xb)) < 1e-6:
                mode, mid = 0, 0
            else:
                mode, mid = 1, int((xa + xb) / 2 if along_x else (ya + yb) / 2)
                nb += 1
        out.append([kind, mode, axis, ra, ax, ay, rb, bx, by, ow, mid] + c[11:])
    # (a wide exit picks the cell that keeps its line off the others, e.g. 794: the lines from 792 and 789 apart): a
    # moved floor line with an end at a way of two or more ROM records tries each record's cell (the layout's own first) and keeps the
    # one whose path lies on top of the fewest other lines; src/map/map_editor.py does the same while drawing)
    if alts:
        def reroute(c, ca, cb, hm):
            c = list(c)
            c[4], c[5], c[7], c[8] = ca[0], ca[1], cb[0], cb[1]
            if hm is not None:
                c[1], c[10] = 1, int(hm) - tsh.get(c[3], 0)
                return c
            xa, ya = door_xy(pos, sc["tiles"], c[3], c[4], c[5], zfix)
            xb, yb = door_xy(pos, sc["tiles"], c[6], c[7], c[8], zfix)
            along_x = c[2] in (0, 1)
            if (abs(ya - yb) if along_x else abs(xa - xb)) < 1e-6:
                c[1], c[10] = 0, 0
            else:
                c[1], c[10] = 1, int((xa + xb) / 2 if along_x else (ya + yb) / 2)
            return c
        wide = alt_ends(sc["conns"], alts)
        floor = [k for k, c in enumerate(out) if c[1] in (0, 1) and c[3] in pos and c[6] in pos]
        paths = {k: line_path(out[k], pos, sc["tiles"], zfix) for k in floor}
        for k in floor:
            c0 = sc["conns"][k]
            if c0[3] not in moved and c0[6] not in moved:
                continue
            if k not in wide or k in side or line_key(c0) in ends:   # (a line dragged sideways, or its ends set by hand, keeps its cells)
                continue
            ca_, cb_ = wide[k]
            hm = lines.get(line_key(c0))
            best = None
            for ca in ca_:
                for cb in cb_:
                    c = reroute(out[k], ca, cb, hm)
                    p = line_path(c, pos, sc["tiles"], zfix)
                    n = sum(overlaps(p, paths[j]) for j in floor if j != k)
                    if best is None or n < best[0]:
                        best = (n, c, p)
            out[k], paths[k] = best[1], best[2]
    jogs = []
    for k, m2, row in sc["jogs"]:
        c = sc["conns"][k]
        if c[3] not in moved and c[6] not in moved and k not in hand_bent:
            jogs.append([k, m2, row])
    return out, jogs + list(side.values()), nb


def write_scene(sc, pos, conns, jogs, path):
    with open(path, "w") as f:
        f.write(sc["head"])
        for r, tl in zip(sc["rooms"], sc["rlines"]):
            r = list(r)
            r[2], r[3] = pos[r[0]]
            f.write("R " + " ".join(map(str, r)) + "\n")
            f.writelines(tl)
        for c in conns:
            f.write("C " + " ".join(map(str, c)) + "\n")
        for j in jogs:
            f.write("J %d %d %d\n" % tuple(j))
        for g in sorted(sc["groups"]):
            f.write("G %d %d\n" % (g, sc["groups"][g]))
        f.writelines(sc["rest"])
        for r, n in sorted(layers(load_above()).items()):
            f.write("P %d %d\n" % (r, n))


def hand_scene(scene_in, scene_out, rooms_json=None):
    """isomap_scene.py's scene (every room at its hand-set place, data/map_overworld.json) with every line routed again with the
    hand-set changes (route: bends, ends, stair / warp lines, a wide exit's cell) -> scene_out; returns (rooms, lines bent)"""
    sc = read_scene(scene_in)
    pos = {r[0]: [r[2], r[3]] for r in sc["rooms"]}
    conns, jogs, nb = route(sc, pos, set(pos), load_lines(), {}, exit_alts(rooms_json) if rooms_json else None)
    write_scene(sc, pos, conns, jogs, scene_out)
    return len(pos), nb


def part_key(rooms_json, rs):
    """what a map was laid out with (its rooms.key): its rooms and every line touching them in the export's rooms.json; src/map/
    map_editor.py lays a map out again when it changed (a new line too, e.g. a new script warp: 348 -> 475)"""
    s = set(rs)
    lines = sorted("%s,%s,%s,%s" % (c["a"], c["b"], c.get("kind"), c.get("oneway", 0))
                   for c in json.load(open(rooms_json, encoding="utf-8"))["conns"] if c["a"][0] in s or c["b"][0] in s)
    return " ".join(map(str, rs)) + "\n" + "\n".join(lines).replace(" ", "")


def render(parts, rooms_json, n, only=None, od_root=None, pics=True, quiet=False):
    """every part's scene (only: that one) into od_root/<part>/ (default build/iso/parts): its rooms at their hand places
    (isomap_scene.py, no automatic layout since 2026-11-24), its lines routed with the hand-set changes (hand_scene); n: the picture's
    number (None: none) -> {part slug: its scene file}"""
    sys.path.insert(0, HERE)
    import isomap_scene
    exe = os.path.abspath(os.path.join(REPO, "build", "iso", "isomap_render.exe"))
    src = os.path.dirname(os.path.abspath(rooms_json))
    scenes = {}
    for name, k, root, rs in parts:
        if only and slug(name) != slug(only):
            continue
        use_part(name)
        od = os.path.join(od_root or parts_root(), slug(name))
        os.makedirs(od, exist_ok=True)
        # (its own input: its rooms and the first room behind each way out: one room for each
        # connection to another map)
        rj = part_input(json.load(open(rooms_json, encoding="utf-8")), parts, (name, k, root, rs), src, os.path.join(od, "input"), pics)
        tiles = os.path.join(os.path.dirname(rj), "tiles.bin")
        scene = os.path.join(od, "layout.scene.txt")
        r = isomap_scene.main([None, rj, scene, "--root", str(root)])
        open(os.path.join(od, "rooms.key"), "w").write(part_key(rooms_json, rs))   # (the rooms and lines it was made with:
        # map_editor.py makes the scene again when they changed)
        nh, nb = hand_scene(scene, os.path.join(od, "hand.scene.txt"), rj)
        scene = os.path.join(od, "hand.scene.txt")
        out = os.path.join(REPO, "build", "iso", "maps", "I%s_%s_a8.png" % (n, slug(name)))   # (n None: no picture, map_editor.py)
        if n is not None:
            subprocess.call([exe, scene, tiles, out, "8x4", str(root), "-ids", "-game"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        scenes[slug(name)] = scene if r == 0 and os.path.isfile(scene) else None
        quiet or print("map_parts: %s: %d rooms (%s), %d lines bent%s" % (name, len(rs), os.path.relpath(HAND, REPO), nb,
                                                                        "" if n is None else ", " + os.path.relpath(out, REPO)))
    return scenes


def game_layouts(rom, rooms_json, base_scene, out_dir):
    """the game's maps: every part laid out (its hand places of
    data/map_<map>.json applied) -> out_dir/layout_<part>.map (over map.bin: isomap_seed.write_layout with base_scene, the scene
    map.bin was packed from) and out_dir/parts.json: [{slug, name, kind, file, rooms: its own rooms (the map that opens there;
    a town's main rooms the town's), anchor: a room of the overworld map it is entered from (the overworld map opened from it is
    centred there)}]"""
    sys.path.insert(0, HERE)
    import isomap_seed
    rooms = json.load(open(rooms_json, encoding="utf-8"))
    parts = split(open(rom, "rb").read(), rooms)
    scenes = render(parts, rooms_json, None, None, os.path.join(out_dir, "parts"), pics=False, quiet=True)
    base_ids = {int(l.split()[1]) for l in open(base_scene) if l[0] == "R"}
    adj = collections.defaultdict(set)
    for c in rooms["conns"]:
        adj[c["a"][0]].add(c["b"][0]); adj[c["b"][0]].add(c["a"][0])
    on = {}
    for name, k, root, rs in parts:
        sc = scenes.get(slug(name))
        if sc:
            on[slug(name)] = {int(l.split()[1]) for l in open(sc) if l[0] == "R"} & base_ids
    ow = next((slug(n) for n, k, _, _ in parts if k == "overworld"), None)
    out, own = [], {}
    for name, k, root, rs in parts:   # (a room's map: a town or dungeon of it before the overworld)
        for r in rs:
            if k != "overworld" or r not in own:
                own[r] = slug(name)
    for name, k, root, rs in parts:
        s_ = slug(name)
        if s_ not in on:
            print("map_parts: %s: no layout, left out of the game" % name)
            continue
        f = "layout_%s.map" % s_
        isomap_seed.write_layout(scenes[s_], os.path.join(out_dir, f), base_scene)
        anchor, seen, todo = -1, {root}, [root]   # (the nearest room on the overworld map, from the part's start)
        while todo and ow in on and anchor < 0:
            nxt = []
            for r in todo:
                if r in on[ow]:
                    anchor = r
                    break
                for v in sorted(adj[r]):
                    if v not in seen:
                        seen.add(v); nxt.append(v)
            todo = nxt
        out.append(dict(slug=s_, name=name, kind=k, file=f, anchor=anchor, rooms=sorted(r for r in on[s_] if own.get(r) == s_)))
    json.dump(out, open(os.path.join(out_dir, "parts.json"), "w"))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    rj_ = json.load(open(a[1], encoding="utf-8"))
    parts = split(open(a[0], "rb").read(), rj_)
    if "--render" in a:   # (the overworld only, unless --part names another or "all")
        part = a[a.index("--part") + 1] if "--part" in a else "overworld"
        render(parts, a[1], int(a[a.index("--render") + 1]), None if part == "all" else part)
    else:
        for name, k, root, rs in parts:
            print("%-22s %-9s %3d rooms: %s" % (name, k, len(rs), " ".join(map(str, rs))))
