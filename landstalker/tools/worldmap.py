#!/usr/bin/env python3
"""worldmap.py ROM OUTDIR  -- the WORLD MAP data from the player's ROM (build step of build.sh / firstrun.py; user 2026-11-29: the isometric map
of Project Tuesday replaces our schematic room map; only visited rooms are shown in the game).

The map code in tools/worldmap/ is taken over from Project Tuesday by opojp (MIT licence, tools/worldmap/LICENSE_ProjectTuesday.txt; the
author agreed), trimmed to the map: isomap_export.py reads every room's floor tiles and pictures from the ROM (with our romroom / romrender /
roomgraph), isomap_scene.py places the rooms at their HAND places (tools/worldmap/map_overworld.json, room ids -> tile positions, no ROM
data), isomap_render packs OUTDIR/map.bin (the rooms' tiles with their pictures) and the layout files (layout.map, layout_overworld.map +
.bake).  Everything written here is ROM-derived: it stays in the build folder (build/worldmap, <exe dir>/worldmap), never in git.

This wrapper: zig caches inside OUTDIR (the player's machine: nothing outside the Project-Friday folders), runs isomap_game.make, then
deletes the export's big work files (tiles / sides / fg, ~630 MB; a new build exports again in ~1 min).  ~1 min, ~150 MB."""
import os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
WM = os.path.join(HERE, "worldmap")


def rooms_table(rom, out):
    """OUTDIR/rooms.txt for the game (patch_worldmap.py): 'B room bit' = the game's visited bit of every room (RoomVisitedFlagLookup $00C74E,
    a word per room = bit number in g_RoomVisitedFlags $FF10C0), 'V room base' = a story variant drawn as its base room (map_rooms.json
    variant_of), 'P base piece x0 y0 x1 y1' = a split room's piece on the map (work/rooms.json piece_of; also a variant of its room)."""
    import json
    data = open(rom, "rb").read()
    lines = ["B %d %d" % (r, (data[0xC74E + 2 * r] << 8) | data[0xC74E + 2 * r + 1]) for r in range(816)]
    for r in json.load(open(os.path.join(WM, "map_rooms.json"), encoding="utf-8"))["rooms"]:
        if r.get("variant_of") is not None:
            lines.append("V %d %d" % (r["id"], r["variant_of"]))
    rj = os.path.join(out, "work", "rooms.json")
    if os.path.isfile(rj):
        for r in json.load(open(rj, encoding="utf-8"))["rooms"]:
            if r.get("piece_of") is not None and r.get("tiles"):
                xs, ys = [q[0] for q in r["tiles"]], [q[1] for q in r["tiles"]]
                lines.append("P %d %d %d %d %d %d" % (r["piece_of"], r["id"], min(xs), min(ys), max(xs), max(ys)))
                lines.append("V %d %d" % (r["id"], r["piece_of"]))
    open(os.path.join(out, "rooms.txt"), "w").write("\n".join(lines) + "\n")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    rom, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    zc = os.path.join(out, "work", "zigcache")
    os.environ.setdefault("ZIG_GLOBAL_CACHE_DIR", zc)
    os.environ.setdefault("ZIG_LOCAL_CACHE_DIR", zc)
    sys.path.insert(0, WM)
    t0 = time.time()
    import isomap_game
    isomap_game.make(rom, out)
    rooms_table(rom, out)
    work = os.path.join(out, "work")
    freed = 0
    for n in ("tiles.bin", "sides.bin", "fg.bin", "export.key", "zigcache"):
        q = os.path.join(work, n)
        if os.path.isdir(q):
            shutil.rmtree(q, ignore_errors=True)
        elif os.path.isfile(q):
            freed += os.path.getsize(q); os.remove(q)
    print("worldmap: %s ready in %.0f s (%.0f MB of work files removed)" % (out, time.time() - t0, freed / 1e6), flush=True)


if __name__ == "__main__":
    main()
