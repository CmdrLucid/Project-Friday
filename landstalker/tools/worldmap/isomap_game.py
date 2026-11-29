"""The game's map (generated beforehand, during a full build or by running this map
generation script): ROM -> OUT_DIR/map.bin, the packed map the game draws from (src/map/patch_map.py, isomap_draw.c).

usage: isomap_game.py ROM [OUT_DIR] [--force]
  OUT_DIR: the game's map folder, by default build/data/map (where the full build makes it and the game reads it)

  1. isomap_export.py ROM OUT_DIR/work   (the rooms and tile pictures; skipped while the ROM and the export's sources are the same)
  2. isomap_scene.py work/rooms.json work/layout.scene.txt   (the rooms at their hand places, data/map_overworld.json; no automatic
     layout since 2026-11-24; every export switch of the environment is left out, so a test switch never changes the game's map)
  3. isomap_render -pack OUT_DIR/map.bin   (the rooms' tiles with their pictures reduced to 8 x 4)
  4. OUT_DIR/layout.map   (the layout: rooms' places, lines; isomap_seed.py write_layout; every seed's: an entrance randomizer
     seed's portals are laid on it in the game, src/map/isomap_seedmap.c, with patch_map.py's tables from work/rooms.json)
  5. make_parts: OUT_DIR/layout_<map>.map, each with its outlines baked (isomap_render -bake: OUT_DIR/layout_<map>.map.bake, the
     room whose outline colours each cell of the tile grid; the game draws the outlines from it, else searches each room's edges)
Nothing is done while OUT_DIR/map.key holds the same ROM and sources (--force: all of it again). The test pictures (build/iso/pQ*,
I<n>) never write here, so improving the map does not replace the game's until this runs (by hand or in a full build:
src/map/patch_map_data.py). Everything here is made from the ROM: it lives in build/ (or the game's data folder), never in git.
Android (TUESDAY_LIB_ONLY=1): the C tools run as libraries (isomap_cc.py LIB), the export's big files are deleted after packing.
"""
import hashlib, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "etc")]   # (lib_progress: staged next to us in tools/, else src/etc)
try:
    from lib_progress import note   # (the Android app's build screen)
except ImportError:
    def note(*a, **k):
        pass
EXPORT_SRC = ["isomap_export.py", "isomap_pix.c", "rom_rooms.py", "generate_floor_value.py", "map_rooms.json", "ap_locks.json"]
MAP_SRC = EXPORT_SRC + ["isomap_scene.py", "isomap_cc.py", "isomap_draw.c", "isomap_render.c", "isomap_game.py", "isomap_seed.py"]


def src_path(name):
    """a source next to this file (src/map/ or the staged tools/), data files from the repo's data/ when run from src/map/"""
    p = os.path.join(HERE, name)
    return p if os.path.isfile(p) else os.path.join(HERE, "..", "..", "data", name)


def key_of(rom, names):
    h = hashlib.sha1(open(rom, "rb").read())
    for n in names:
        if n == "map_rooms.json":   # (only what the map reads from it: each room's floor, rom_rooms.py; a new room name made the
            rooms = json.load(open(src_path(n), encoding="utf-8"))["rooms"]   # whole export run again, ~6 minutes)
            data = json.dumps(sorted((r["id"], r.get("floor"), r.get("drawn_as"), r.get("drawn_swapped"), json.dumps(r.get("split"))) for r in rooms)).encode()
        elif n == "ap_locks.json":   # (only what isomap_export.py reads from it: script_warps, exit_marks, mark_front; 193's exit
            # to 196 moved to 21,32 while the map stayed "up to date"; a new lock or event must not make the map again)
            d = json.load(open(src_path(n), encoding="utf-8"))
            data = json.dumps([[(w.get("from"), w.get("to")) for w in d.get("script_warps", [])],
                               [(m["exit"], m["at"], m.get("to")) for m in d.get("exit_marks", [])],
                               [(m["room"], m["at"]) for m in d.get("mark_front", [])]]).encode()   # (mark_front: a mark drawn over the tiles)
        else:
            data = open(src_path(n), "rb").read()
        h.update(n.encode() + b"\0" + data)
    if "isomap_export.py" in names:   # (the elevators of the logic's export, isomap_export.ap_twoway: a group changed by hand redraws)
        sys.path.insert(0, HERE)
        import isomap_export
        h.update(b"elevators\0" + json.dumps(sorted(sorted(e) for e in isomap_export.ap_twoway())).encode())
    return h.hexdigest()


def clean_env():
    """the environment without the map tools' switches (every name they read, except TUESDAY_*)"""
    names = set()
    for n in MAP_SRC:
        if n.endswith((".py", ".c")):
            t = open(src_path(n), encoding="utf-8", errors="replace").read()
            names.update(re.findall(r'(?:getenv\(|environ\.get\(|environ\[)"([A-Z][A-Z0-9_]*)"', t))
    env = {k: v for k, v in os.environ.items() if k not in names or k.startswith("TUESDAY_")}
    env["PYTHONUNBUFFERED"] = "1"
    return env


def run(cmd, env, log):
    print("isomap_game: " + " ".join(os.path.basename(c) if i < 2 else c for i, c in enumerate(cmd)), flush=True)
    with open(log, "a") as lf:
        lf.write("\n$ %s\n" % " ".join(cmd))
        lf.flush()
        r = subprocess.call(cmd, stdout=lf, stderr=subprocess.STDOUT, env=env)
    if r:
        sys.exit("isomap_game: failed (%d), see %s" % (r, log))


PART_SRC = ["map_parts.py", "isomap_seed.py", "dungeons.json"]   # (+ every hand file, data/map_<map>.json: hand_files)


def hand_files():
    """the maps' hand places (src/map/map_editor.py): data/map_<map>.json (staged next to us in tools/), not map_rooms.json"""
    d = HERE if any(f.startswith("map_") and f.endswith(".json") and f != "map_rooms.json" for f in os.listdir(HERE)) else os.path.join(HERE, "..", "..", "data")
    return sorted(os.path.join(d, f) for f in os.listdir(d) if f.startswith("map_") and f.endswith(".json") and f != "map_rooms.json")


def make_parts(rom, out, key, force=False):
    """the game's maps: every part of src/map/map_parts.py (the
    overworld, each dungeon, each town) laid out with its hand places -> OUT/layout_<map>.map and OUT/parts.json (map_parts.game_layouts:
    over map.bin, the whole map's pictures; the minimap and an entrance randomizer seed keep layout.map). Again when map.bin or a part's
    source changed (a hand file moved in the editor: ~30 s, not the whole map)"""
    h = hashlib.sha1(key.encode())
    for n in PART_SRC:
        h.update(n.encode() + b"\0" + open(src_path(n), "rb").read())
    for f in hand_files():
        h.update(os.path.basename(f).encode() + b"\0" + open(f, "rb").read())
    pk, pkf = h.hexdigest(), os.path.join(out, "parts.key")
    if not force and os.path.isfile(os.path.join(out, "parts.json")) and os.path.isfile(pkf) and open(pkf).read().strip() == pk             and all(os.path.isfile(os.path.join(out, p["file"] + ".bake")) for p in json.load(open(os.path.join(out, "parts.json")))):
        print("isomap_game: the maps are up to date")
        return
    t0 = time.time()
    note("Map: the dungeons' and towns' maps", force=True)
    sys.path.insert(0, HERE)
    import map_parts
    work = os.path.join(out, "work")
    if os.path.isfile(pkf):
        os.remove(pkf)
    ps = map_parts.game_layouts(rom, os.path.join(work, "rooms.json"), os.path.join(work, "layout.scene.txt"), out)
    import isomap_cc   # (each map's outlines baked: OUT/<layout>.map.bake, isomap_draw.c imap_bake; the game draws the outlines from
    tool = isomap_cc.build_tool("isomap_render", work)   # it instead of searching each room's edges on every chunk)
    log = os.path.join(out, "map.log")
    for p in ps:
        lf = os.path.join(out, p["file"])
        run(tool + [os.path.join(out, "map.bin"), "-", "-", "8x4", str(p["anchor"] if p["anchor"] >= 0 else 592), "-layout", lf, "-bake", lf + ".bake"], clean_env(), log)
    open(pkf, "w").write(pk + "\n")
    print("isomap_game: %d maps (%s) in %.0f s" % (len(ps), ", ".join(p["slug"] for p in ps), time.time() - t0), flush=True)


def make(rom, out, force=False):
    """-> path of map.bin (made or already up to date), with the maps of make_parts"""
    rom, out = os.path.abspath(rom), os.path.abspath(out)
    bin_, keyf = os.path.join(out, "map.bin"), os.path.join(out, "map.key")
    key = key_of(rom, MAP_SRC)
    if not force and os.path.isfile(bin_) and os.path.isfile(os.path.join(out, "layout.map")) and os.path.isfile(keyf) and open(keyf).read().strip() == key:
        print("isomap_game: the map is up to date (%s)" % bin_)
        make_parts(rom, out, key)
        return bin_
    t0 = time.time()
    work = os.path.join(out, "work")
    os.makedirs(work, exist_ok=True)
    log = os.path.join(out, "map.log")
    open(log, "w").close()
    env = clean_env()
    py = sys.executable
    ekey, ekf = key_of(rom, EXPORT_SRC), os.path.join(work, "export.key")
    if force or not (os.path.isfile(ekf) and open(ekf).read().strip() == ekey and os.path.isfile(os.path.join(work, "tiles.bin"))):
        if os.path.isfile(ekf):
            os.remove(ekf)
        note("Map 1 of 3: reading the rooms from the ROM", force=True)
        run([py, src_path("isomap_export.py"), rom, work], env, log)
        open(ekf, "w").write(ekey + "\n")
    print("isomap_game: export done (%.0f s)" % (time.time() - t0), flush=True)
    note("Map 2 of 3: placing the rooms", force=True)
    run([py, src_path("isomap_scene.py"), os.path.join(work, "rooms.json"), os.path.join(work, "layout.scene.txt")], env, log)
    sys.path.insert(0, HERE)
    import isomap_cc
    note("Map 3 of 3: drawing the map", force=True)
    tool = isomap_cc.build_tool("isomap_render", work)
    tmp = bin_ + ".tmp"
    run(tool + [os.path.join(work, "layout.scene.txt"), os.path.join(work, "tiles.bin"), "-", "8x4", "592", "-pack", tmp], env, log)
    os.replace(tmp, bin_)
    import isomap_seed   # (the layout in its own file, so the normal map layout
    isomap_seed.write_layout(os.path.join(work, "layout.scene.txt"), os.path.join(out, "layout.map"))   # can be baked in saves)
    open(keyf, "w").write(key + "\n")
    if isomap_cc.LIB:   # (the device's storage: 630 MB of export files, made again only when the map changes; rooms.json stays:
        for n in os.listdir(work):   # patch_map.py's seed map tables read it, every build)
            q = os.path.join(work, n)
            if n in ("rooms.json", "layout.scene.txt"):   # (patch_map.py's seed map tables read it; make_parts lays the maps over the
                continue                                 # scene)
            shutil.rmtree(q, ignore_errors=True) if os.path.isdir(q) else os.remove(q)
    print("isomap_game: %s (%.1f MB) in %.0f s" % (bin_, os.path.getsize(bin_) / 1e6, time.time() - t0), flush=True)
    make_parts(rom, out, key, True)
    return bin_


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) not in (1, 2):
        sys.exit(__doc__)
    make(a[0], a[1] if len(a) == 2 else os.path.join(HERE, "..", "..", "build", "data", "map"), "--force" in sys.argv)
