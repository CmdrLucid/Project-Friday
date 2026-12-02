#!/usr/bin/env python3
"""generate_floor_value.py: work out each room's floor from the ROM and save it in data/map_rooms.json ("floor").

  python src/map/generate_floor_value.py [ROM]        (ROM: default Landstalker.md in the repo root)

NOT part of the build (floors are not remade on every build, so they are saved): everything
else only reads the saved floors. Run this by hand, only when asked, e.g. after a change to the floor
rules below; then look at the clashes it prints and at the map.
It rewrites data/map_rooms.json in place (one room per line, ids and names kept), setting "floor" on every room it
finds a floor for. Rooms of the map that get no floor print as a note; the build takes 0 for them.

How it works: it runs src/map/rom_rooms.py (rooms, doors, connections, stairs, drops) and hands it find_floors() below
through its FLOOR_FIND hook. The rules (all from the ROM, no hand-kept list):
 * one walk over the connections from the lowest room of each set of joined rooms (floor 0): stairs up +1, down -1, any
   other door the same floor; drops and ladders down holes after those (they only say the room below is lower: one or
   more floors down; the same floor is a clash); warp pads last (the same floor, never a clash); warps without a warp pad left out (rom_rooms.is_warp: floor type 09, plain floor at both ends);
 * ramp rooms: a room whose plain doors lie RAMP_STEP or more height steps apart; its upper doors go up a floor;
 * a ramp that causes a clash is taken back (any ramp; else two together near the clash);
 * small ramps: a room next to a clash whose doors differ less made a ramp when that leaves fewer clashes;
 * two rooms whose links disagree on the floor change are walked like warp pads.
 * long stairs: while a drop does not land lower, the staircase that fixes it best counts as two floors.
Debug env: CLASHDBG=room,... (each connection of those rooms), CELLDBG="room,x,y;..." (cells around), RAMPUPS=1."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
DATA = os.path.join(REPO, "data", "map_rooms.json")
RAMP_STEP = 4   # a ramp room's doors lie this many height steps apart or more


def find_floors(ctx):   # -> floor per room, clashes (room, room, the floor it gives, the floor it has)
    conns, updown, fall_ud, get_hm, out, note = (ctx[k] for k in ("conns", "updown", "fall_ud", "get_hm", "out", "note"))
    is_warp, FALL_TABLE = ctx["is_warp"], ctx["FALL_TABLE"]
    # Ladders down holes (rom_rooms.py LADDER_STAIRS: stairs for the layout) are drops for the floors: one or more floors
    # down (726 ->
    # 271 and 545 -> 290 as one floor each pinned both ends of Destel Well, so 272 -> 270, 279 -> 275, 280 -> 278 fell onto the
    # same floor; a drop onto the same floor is a clash now)
    HOLE_LINKS = (FALL_TABLE, ctx.get("LADDER_REC"))
    # Floors (debug: a floor number on all rooms; stairs up +1 floor, down -1, start with 0, dropping down a hole -1): from the lowest room of each set of joined rooms (0),
    # one walk over the connections: stairs up +1, down -1, a drop -1 (updown), any other door the same floor; a room reached
    # again at another floor keeps its first, printed as a clash
    # (no hand-kept floor changes: the old floor_changes file is gone; ramps are found from the height map below)
    lift = {}   # (a ramp room's upper doors)
    stair_x2 = {}   # (stairs counted as two floors (2) or flat (0): the long stairs pass below)
    drop_doors = set()   # (plain doors given a drop's floor change)
    # Drops in a loop (418 falls to 419, 419 to 420, 420 back to 418): rooms that drops lead round in a circle back to the first can't each be a floor lower; a drop whose two rooms
    # reach each other by drops alone keeps the same floor
    fall_to = {}
    for (r, x, y, t), u in fall_ud.items():
        if u < 0:
            fall_to.setdefault(r, set()).add(t)
    def falls_reach(a):
        seen, q = {a}, [a]
        while q:
            for t in fall_to.get(q.pop(), ()):
                if t not in seen:
                    seen.add(t); q.append(t)
        return seen
    fall_loop = {frozenset((r, t)) for r in fall_to for t in fall_to[r] if r in falls_reach(t)}
    if fall_loop:
        note("floors: drops in a loop, same floor: %s" % ", ".join("%d - %d" % tuple(sorted(k)) for k in sorted(fall_loop, key=sorted)))
    def floor_walk():   # -> floor per room, clashes (room, room, the floor it gives, the floor it has)
        floor_of, links, clash, pend = {}, {}, [], []
        for c in conns:
            if is_warp(c) and not any(((get_hm(r) or {}).get((x, y)) or 0) & 0x3F == 8 for (r, x, y) in ((c["r1"], c["x1"], c["y1"]), (c["r2"], c["x2"], c["y2"]))):
                continue   # (a warp without a pad end: no floor relation; warp pads are walked last, below)
            ends = ((c["r1"], c["x1"], c["y1"], c["r2"]), (c["r2"], c["x2"], c["y2"], c["r1"]))
            ch = [updown.get(e, 0) for e in ends]
            pad = c["addr"] != FALL_TABLE and any(((get_hm(r) or {}).get((x, y)) or 0) & 0x3F == 8 for (r, x, y, t) in ends)
            if c["addr"] == FALL_TABLE and frozenset((c["r1"], c["r2"])) in fall_loop:
                ch = [0, 0]
            if frozenset(e[:3] for e in ends) in stair_x2:
                ch = [stair_x2[frozenset(e[:3] for e in ends)] * v for v in ch]
            for i in (0, 1):   # (a ramp's upper door (lift -1): a floor up going out through it, down coming in; a lower door (+1):
                for e, sg in ((ends[i], 1), (ends[1 - i], -1)):   # a floor down going out)
                    if e[:3] in lift:
                        ch[i] += sg * -lift[e[:3]]
            if c["addr"] in HOLE_LINKS and ch != [0, 0]:
                pad = 2   # (a drop: walked after the doors, stairs and ramps, see below)
            pend.append((ends, ch, int(pad)))
        # Two rooms joined by links that disagree on the floor change (a small loop between them; Mir Tower 751
        # - 754 stairs down and a plain door, both right: the floor between them doesn't matter): those links say nothing about floors, walked as warp pads (last, the same floor, never a clash)
        # A plain door between two rooms a drop also joins (90 has stairs up and stairs down, and
        # 104 drops into it; 90's door to 104 sits on a step 5 heights above its floor): the way back up, a floor like the drop
        drop_ch = {}
        for ends, ch, pad in pend:
            if pad == 2:
                drop_ch[(ends[0][0], ends[1][0])] = ch[0]; drop_ch[(ends[1][0], ends[0][0])] = ch[1]
        for i, (ends, ch, pad) in enumerate(pend):
            dc = drop_ch.get((ends[0][0], ends[1][0]))
            if dc and pad == 0 and ch == [0, 0] and ends[0] not in updown and ends[1] not in updown:
                pend[i] = (ends, [dc, -dc], pad); drop_doors.add(tuple(sorted((ends[0][0], ends[1][0]))))
        pair_ch = {}
        for ends, ch, pad in pend:
            if pad != 2:
                a, b = ends[0][0], ends[1][0]
                pair_ch.setdefault((a, b), set()).add(ch[0]); pair_ch.setdefault((b, a), set()).add(ch[1])
        for ends, ch, pad in pend:
            if pad != 2 and len(pair_ch[(ends[0][0], ends[1][0])]) > 1:
                pad = 1
            for (r, x, y, t), u in zip(ends, ch):
                links.setdefault(r, []).append((t, u, pad))
        for r0 in sorted(set(links) | set(out)):
            if r0 in floor_of:
                continue
            # Warp pads (floor type 08 at an end; a warp never decides the floor, the other
            # connections do and the warp goes up/down floors to compensate; 123 - 126 and
            # 125 - 131 are warps that go up a floor): walked last, only to a room nothing else reaches (then the same floor),
            # never a clash
            # Drops (Swamp Shrine 23 falls two floors into 6): a drop only says the room below is lower; walked after the doors, stairs and ramps, before the warp
            # pads, setting a floor (one down) only for a room nothing else reached; a clash when the room below is not lower (it was
            # only when higher: Mir Tower 750 -> 756 both floor 0; now printed as a clash, its floors the same)
            floor_of[r0], q, later = 0, [r0], []
            while q or later:
                if not q:
                    later.sort(key=lambda z: z[3] != 2)   # (drops before warp pads)
                    r, t, u, pad = later.pop(0)
                    if t not in floor_of:
                        floor_of[t] = floor_of[r] + (u if pad == 2 else 0); q.append(t)
                    elif pad == 2 and (floor_of[t] - floor_of[r]) * u <= 0 and (min(r, t), max(r, t)) not in {(min(a, b), max(a, b)) for a, b, f, g in clash}:
                        clash.append((r, t, floor_of[r] + u, floor_of[t]))
                    continue
                r = q.pop(0)
                for t, u, pad in sorted(links.get(r, [])):
                    if pad:
                        later.append((r, t, u, pad))
                    elif t not in floor_of:
                        floor_of[t] = floor_of[r] + u; q.append(t)
                    elif floor_of[t] != floor_of[r] + u and (min(r, t), max(r, t)) not in {(min(a, b), max(a, b)) for a, b, f, g in clash}:
                        clash.append((r, t, floor_of[r] + u, floor_of[t]))
        return floor_of, clash

    # Ramp rooms found by themselves (a room with exits on different heights is a ramp, with no other evidence needed;
    # 192, 195, 215, 216): every room whose plain doors (no stairs, no drop; the cells
    # of its connection records; height = low 4 bits of the height map) lie RAMP_STEP or more height steps apart is a ramp
    # room: its plain doors at least RAMP_STEP above its lowest are its upper doors (a floor up)
    door_h, door_to = {}, {}
    for c in conns:
        if c["addr"] != FALL_TABLE:
            for (r, x, y, t) in ((c["r1"], c["x1"], c["y1"], c["r2"]), (c["r2"], c["x2"], c["y2"], c["r1"])):
                v = (get_hm(r) or {}).get((x, y))
                if v is not None and (r, x, y, t) not in updown:
                    door_h.setdefault(r, {})[(x, y)] = (v >> 8) & 0x0F
                    door_to.setdefault((r, x, y), set()).add(t)
    ramp_rooms, auto_ramps, flipped = {key[0] for key in lift}, [], []
    stair_h = {}   # (each room's stair ends' heights: stairs only, no drops or ladders)
    for c in conns:
        if c["addr"] in HOLE_LINKS:
            continue
        for e in ((c["r1"], c["x1"], c["y1"], c["r2"]), (c["r2"], c["x2"], c["y2"], c["r1"])):
            v = (get_hm(e[0]) or {}).get(e[1:3])
            if e in updown and updown[e] and v is not None:
                stair_h.setdefault(e[0], []).append((v >> 8) & 0x0F)
    for r in sorted(door_h):
        if r in ramp_rooms or max(door_h[r].values()) - min(door_h[r].values()) < RAMP_STEP:
            continue
        lo = min(door_h[r].values())
        hi = [(x, y) for (x, y), h in door_h[r].items() if h >= lo + RAMP_STEP]
        low_to = {t for (x, y), h in door_h[r].items() if h < lo + RAMP_STEP for t in door_to[(r, x, y)]}
        hi = [d for d in hi if not door_to[(r,) + d] & low_to]   # (not to a room it also reaches by a low door: one map at two heights;
        # 567 - 582 two doors at heights 4 and 2: both on the same map, so the difference in height doesn't matter)
        if not hi:
            continue
        # Which side is the room's own level (179: 179-178 is a plain door and 179-174's stairs are on the same height as 178,
        # so no ramp between those exits): when the room's stairs (their ends in it) all lie
        # nearer its upper doors' height than its lowest door's, the upper side is its level: its low doors are the ramp's, a floor
        # down going out through them (179: door to 178 at 5, stairs to 174 at 4, door to 180 at 1)
        st = [h for h in stair_h.get(r, ())]
        hmin_hi = min(door_h[r][d] for d in hi)
        if st and all(abs(h - hmin_hi) < abs(h - lo) for h in st):
            low = [d for d, h in door_h[r].items() if h < lo + RAMP_STEP and not door_to[(r,) + d] & {t for d2 in hi for t in door_to[(r,) + d2]}]
            if not low:
                continue
            for x, y in low:
                lift[(r, x, y)] = 1
            flipped.append(r)
        else:
            for x, y in hi:
                lift[(r, x, y)] = -1
        ramp_rooms.add(r); auto_ramps.append(r)
    floor_of, clash = floor_walk()
    def ups(r):   # (a ramp room's doors with a floor change: upper ones, or lower ones when its upper side is its level)
        return [e for e in lift if e[0] == r]
    not_ramps = []
    all_nb = {}
    for c in conns:
        all_nb.setdefault(c["r1"], set()).add(c["r2"]); all_nb.setdefault(c["r2"], set()).add(c["r1"])
    def try_off(rs):   # -> floors and clashes with ramps rs taken back
        es = {e: lift[e] for r in rs for e in ups(r)}
        for e in es:
            del lift[e]
        fl, cl = floor_walk()
        lift.update(es)
        return fl, cl
    for _ in range(200):   # (all ramps are tried unless something contradicts them; 215 - 216
        # clashed with 195 - 216's drop: a ramp room in a clash taken back, the one that leaves the fewest clashes, only when fewer)
        best = None
        for r in sorted(auto_ramps):   # (any ramp, not only the two rooms of a clash: Swamp Shrine 18 -> 17 clashed
            # through 23's ramp up to 27, four rooms away: it looks like a ramp, but the map layout doesn't fit with it)
            fl, cl = try_off([r])
            if len(cl) < len(clash) and (best is None or len(cl) < len(best[2])):
                best = ([r], fl, cl)
        if best is None and clash:   # (no one ramp helps: two together, of the ramps within 3 links of a clash; KN
            # Labyrinth 389 -> 390: 390's and 387's ramps both up in one loop, 384, 387, 389, 390 all one floor)
            near = {r for a, b, f, g in clash for r in (a, b)}
            for _ in range(3):
                near |= {t for r in near for t in all_nb.get(r, ())}
            cand = sorted(r for r in auto_ramps if r in near)
            for i, r in enumerate(cand):
                for r2 in cand[i + 1:]:
                    fl, cl = try_off([r, r2])
                    if len(cl) < len(clash) and (best is None or len(cl) < len(best[2])):
                        best = ([r, r2], fl, cl)
        if best is None:
            break
        rs, floor_of, clash = best
        for r in rs:
            for e in ups(r):
                del lift[e]
            auto_ramps.remove(r); ramp_rooms.discard(r); not_ramps.append(r)
    if not_ramps:
        note("floors: not ramps after all (a clash otherwise): %s" % ", ".join(map(str, sorted(not_ramps))))
    # Small ramps (Mercator 668 -> 704 stairs up, both onto 630 at heights 1 and 4: two rooms that each go up a little, back
    # onto 630 at a higher place): a room by a clash (by a plain door) whose doors
    # lie fewer than RAMP_STEP apart made a ramp when that leaves fewer clashes, its doors in the upper half of its heights
    # (not to a room it also reaches by a low door) its upper doors; the one that leaves the fewest first
    plain_nb = {}
    for (r, x, y), ts in door_to.items():
        for t in ts:
            plain_nb.setdefault(r, set()).add(t)
    def small_ups(r):
        lo, hi_h = min(door_h[r].values()), max(door_h[r].values())
        cut = lo + max(1, (hi_h - lo + 1) // 2)
        low_to = {t for (x, y), h in door_h[r].items() if h < cut for t in door_to[(r, x, y)]}
        return [(r, x, y) for (x, y), h in door_h[r].items() if h >= cut and not door_to[(r, x, y)] & low_to]
    small_ramps = []
    for _ in range(100):
        best = None
        near = {t for a, b, f, g in clash for r in (a, b) for t in plain_nb.get(r, set()) | {r}}
        for r in sorted(near):
            if r in ramp_rooms or r not in door_h or max(door_h[r].values()) == min(door_h[r].values()):
                continue
            es = small_ups(r)
            if not es:
                continue
            for e in es:
                lift[e] = -1
            fl, cl = floor_walk()
            for e in es:
                del lift[e]
            if len(cl) < len(clash) and (best is None or len(cl) < len(best[2])):
                best = (r, fl, cl)
        if best is None:
            break
        r, floor_of, clash = best
        for e in small_ups(r):
            lift[e] = -1
        ramp_rooms.add(r); small_ramps.append(r)
    if small_ramps:
        note("floors: small ramps (a clash otherwise): %s" % ", ".join(map(str, sorted(small_ramps))))
    # Long stairs (752 -> 750 -> 756 was drawn as 752 -> 756 -> 750, a fall through the ground in 750; Mir Tower: 750's stairs up to 754 and 756's up to 751 put 750 and 756 on one floor, so
    # the drop 750 -> 756 fell onto the same floor): a drop must land a floor lower at least; while a drop clashes, a staircase
    # counts as two floors, or a short one (doors fewer than RAMP_STEP height steps apart: 754 - 751, 3) as none, where that
    # leaves fewer drop clashes and no more clashes in all; one change, else two together of the stairs within 3 links of the
    # clash (the fewest clashes, then the most height steps between the doors of a two-floor one)
    drop_pairs = {frozenset((c["r1"], c["r2"])) for c in conns if c["addr"] in HOLE_LINKS}
    def drop_clashes(cl):
        return sum(1 for a, b, f, g in cl if frozenset((a, b)) in drop_pairs)
    def door_h(r, x, y):
        return (((get_hm(r) or {}).get((x, y)) or 0) >> 8) & 0x0F
    stairs, nb = [], {}
    for c in conns:
        nb.setdefault(c["r1"], set()).add(c["r2"]); nb.setdefault(c["r2"], set()).add(c["r1"])
        ends = ((c["r1"], c["x1"], c["y1"], c["r2"]), (c["r2"], c["x2"], c["y2"], c["r1"]))
        if c["addr"] not in HOLE_LINKS and not is_warp(c) and any(e in updown for e in ends):
            k, h = frozenset(e[:3] for e in ends), abs(door_h(*ends[0][:3]) - door_h(*ends[1][:3]))
            stairs.append((k, 2, h, (c["r1"], c["r2"])))
            if h < RAMP_STEP:
                stairs.append((k, 0, -h, (c["r1"], c["r2"])))
    def try_set(opts):
        for k, m, h, rr in opts:
            stair_x2[k] = m
        fl, cl = floor_walk()
        for k, m, h, rr in opts:
            del stair_x2[k]
        return fl, cl
    long_stairs = []
    while drop_clashes(clash):
        best = None
        free = [o for o in stairs if o[0] not in stair_x2]
        for o in free:
            fl, cl = try_set([o])
            if drop_clashes(cl) < drop_clashes(clash) and len(cl) <= len(clash) and (best is None or (len(cl), -o[2]) < best[0]):
                best = ((len(cl), -o[2]), [o], fl, cl)
        if best is None:
            near = {r for a, b, f, g in clash if frozenset((a, b)) in drop_pairs for r in (a, b)}
            for _ in range(3):
                near |= {t for r in near for t in nb.get(r, ())}
            cand = [o for o in free if set(o[3]) & near]
            for i_, o1 in enumerate(cand):
                for o2 in cand[i_ + 1:]:
                    if o1[0] == o2[0]:
                        continue
                    fl, cl = try_set([o1, o2])
                    if drop_clashes(cl) < drop_clashes(clash) and len(cl) <= len(clash) and (best is None or (len(cl), -o1[2] - o2[2]) < best[0]):
                        best = ((len(cl), -o1[2] - o2[2]), [o1, o2], fl, cl)
        if best is None:
            break
        for k, m, h, rr in best[1]:
            stair_x2[k] = m
            long_stairs.append("%d - %d %s" % (rr[0], rr[1], "two floors" if m == 2 else "flat"))
        floor_of, clash = best[2], best[3]
    if long_stairs:
        note("floors: stairs changed (a drop clash otherwise): %s" % ", ".join(long_stairs))
    if os.environ.get("CLASHDBG"):   # (test: each connection of the rooms given: its doors' heights, kind, the floor change, floors)
        for r in map(int, os.environ["CLASHDBG"].split(",")):
            for c in conns:
                if r not in (c["r1"], c["r2"]):
                    continue
                i = 0 if c["r1"] == r else 1
                me = (c["r%d" % (i + 1)], c["x%d" % (i + 1)], c["y%d" % (i + 1)], c["r%d" % (2 - i)])
                ot = (c["r%d" % (2 - i)], c["x%d" % (2 - i)], c["y%d" % (2 - i)], c["r%d" % (i + 1)])
                kind = "drop" if c["addr"] == FALL_TABLE else "stairs" if me in updown or ot in updown else "door"
                hm1 = ((get_hm(me[0]) or {}).get(me[1:3]) or 0) >> 8 & 15; hm2 = ((get_hm(ot[0]) or {}).get(ot[1:3]) or 0) >> 8 & 15
                note("clashdbg %d (F%s) -> %d (F%s): %s, door %d,%d height %d%s -> door %d,%d height %d%s" % (r, floor_of.get(r), ot[0], floor_of.get(ot[0]), kind,
                     me[1], me[2], hm1, " ramp up" if me[:3] in lift else "", ot[1], ot[2], hm2, " ramp up" if ot[:3] in lift else ""))
    if os.environ.get("CELLDBG"):   # (test: room,x,y;...: floor type / height of the cells around)
        for t in os.environ["CELLDBG"].split(";"):
            r, x, y = map(int, t.split(","))
            hm = get_hm(r) or {}
            for dy in range(-4, 5):
                note("celldbg %d %d,%d row %+d: %s" % (r, x, y, dy, " ".join("--:-" if hm.get((x + dx, y + dy)) is None else "%02x:%x%s" % (hm[(x + dx, y + dy)] & 0x3F, (hm[(x + dx, y + dy)] >> 8) & 15, "*" if (dx, dy) == (0, 0) else " ") for dx in range(-4, 5))))
    if os.environ.get("RAMPUPS"):   # (test: each ramp room found and its upper doors)
        for r in sorted(auto_ramps):
            note("rampups %d: %s" % (r, sorted([e[1], e[2]] for e in ups(r))))
    if drop_doors:
        note("floors: doors beside a drop, a floor like it: %s" % ", ".join("%d - %d" % k for k in sorted(drop_doors)))
    if auto_ramps:
        note("floors: ramp rooms found: %s" % ", ".join(map(str, sorted(auto_ramps))))
    if flipped:
        note("floors: ramp rooms whose upper side is their level (stairs there; the low doors go down): %s" % ", ".join(map(str, sorted(flipped))))
    if ctx.get("ramps_out") is not None:   # (the ramp rooms, for the isometric map: a ramp room's id drawn blue)
        ctx["ramps_out"][:] = sorted(ramp_rooms)
    return floor_of, clash


def load_rom_rooms():
    """a fresh copy of src/map/rom_rooms.py (its globals: rom_rooms, ROM_EXTRA, FLOOR_FIND, ...)"""
    import importlib.util
    spec = importlib.util.spec_from_file_location("rom_rooms", os.path.join(HERE, "rom_rooms.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return vars(m)


def ramp_rooms_of(rom):   # -> the ramp rooms, worked out from the ROM as main() does (nothing written)
    ns = load_rom_rooms()
    ramps = []
    ns["FLOOR_FIND"] = lambda ctx: find_floors(dict(ctx, LADDER_REC=ns.get("LADDER_REC"), ramps_out=ramps))
    ns["rom_rooms"](rom)
    return ramps


def main():
    rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "Landstalker.md")
    if not os.path.isfile(rom):
        sys.exit("generate_floor_value.py: no ROM (%s)" % rom)
    ns = load_rom_rooms()
    got = {}

    def hook(ctx):
        got["floors"], got["clash"] = find_floors(dict(ctx, LADDER_REC=ns.get("LADDER_REC")))
        return got["floors"], got["clash"]
    ns["FLOOR_FIND"] = hook
    shapes, _ = ns["rom_rooms"](rom)
    floors = got["floors"]
    d = json.load(open(DATA, encoding="utf-8"))
    ids = {r["id"] for r in d["rooms"]}
    changed = 0
    for r in d["rooms"]:
        f = floors.get(r["id"])
        if f is None:
            changed += r.pop("floor", None) is not None
        elif r.get("floor") != f:
            r["floor"] = f
            changed += 1
    missing = sorted(r for r in shapes if r not in floors)
    if missing:
        print("generate_floor_value.py: rooms of the map without a floor (the build takes 0): %s" % ", ".join(map(str, missing)))
    extra = sorted(r for r in floors if r not in ids)
    if extra:
        print("generate_floor_value.py: rooms with a floor but not in map_rooms.json (not saved): %s" % ", ".join(map(str, extra)))
    rest = {k: v for k, v in d.items() if k != "rooms"}
    text = '{\n"rooms": [\n' + ",\n".join("    " + json.dumps(r, ensure_ascii=False) for r in d["rooms"]) + "\n]"
    text += "".join(",\n%s: %s" % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in rest.items()) + "\n}\n"
    json.loads(text)
    with open(DATA, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("generate_floor_value.py: %d rooms with a floor, %d changed, %d clashes; written to data/map_rooms.json"
          % (sum(1 for r in d["rooms"] if "floor" in r), changed, len(got["clash"])))
    for c in got["clash"]:
        print("generate_floor_value.py: clash: %s" % (c,))


if __name__ == "__main__":
    main()
