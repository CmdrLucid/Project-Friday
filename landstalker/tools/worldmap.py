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
