#!/usr/bin/env python3
"""pack_rooms.py OUT [FOLDER ... | all]  -- (all = every room folder + the island landscape/insel.* + the caves cavern/ + the mainland of the opening landscape_kalva/ + what is left of outdoor_ground: `pack_rooms.py remake/room_models all` refreshes git) the room models as a package for other players (HANDOFF -523): copies the .glb of the room folders
(default: outdoor_ground dungeon_rooms town_rooms castle_rooms) from ~/.landstalker_remake/assets (or LANDSTALKER_REMAKE_ASSETS) to OUT/<folder>/,
every picture moved out of the .glb into ONE shared folder OUT/textures/<md5>.<ext> (the .glb points to it with the uri ../textures/...).
Measured 2026-12-25: 357 MB of pictures inside 1434 room files, only 13 MB of them different.  No .blend, nothing else; the pictures stay byte for byte the same.
In git since 2026-12-26 as remake/room_models/ (user: the room package becomes part of the one package with everything else, no extra file, 'daher auch hoch'): dungeon_rooms town_rooms castle_rooms
massan_rooms ost_rooms destel_rooms.  On a fresh machine copy the contents of remake/room_models/ into the asset folder.  Every new version of a room stays in the history of git for good: refresh it for a
release or a finished area, not after every build.  The finished island lies beside them (remake/room_models/landscape/insel.*, a copy of <assets>/landscape).  Since 2026-12-27 also what the game still needs of outdoor_ground (GROUND, PAINTS; user: ja)."""
import glob, hashlib, json, os, shutil, struct, sys
# everything that lies in remake/room_models/ (user 2026-12-27: all rooms at once, 'wir koennen immer noch nachbessern')
ALL = [a + "_rooms" for a in "dungeon town castle massan ost destel brunnen see mine tibor klein labyrinth palace kazalt finale".split()]

# of the old grounds only what the island does not cover (user 2026-12-27: they are like all the other rooms): 32 seen from the tower, 142 + 148 opening, 226 hideout, 544 pier; and the paints of the island (godot/landscape.gd _tex)
GROUND = [32, 142, 148, 226, 544]
PAINTS = "beach_sand court_pave route_rock route_rock_n town_dirt town_grass".split()

def pack(src, dst, tex):
    b = open(src, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 20 + n
    binary = b""
    if o < len(b): ln, kind = struct.unpack("<II", b[o:o + 8]); binary = b[o + 8:o + 8 + ln]
    views = j.get("bufferViews", []); moved = set()
    for im in j.get("images", []):
        if "bufferView" not in im: continue
        v = views[im["bufferView"]]; data = binary[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
        ext = {"image/jpeg": "jpg", "image/png": "png"}.get(im.get("mimeType"), "bin"); name = "%s.%s" % (hashlib.md5(data).hexdigest(), ext)
        p = os.path.join(tex, name)
        if not os.path.exists(p): open(p, "wb").write(data)
        moved.add(im["bufferView"]); del im["bufferView"]; im["uri"] = "../textures/" + name
    # the binary chunk without the pictures: every remaining view keeps its bytes, offsets packed anew (4 byte steps)
    keep = [i for i in range(len(views)) if i not in moved]; new_bin = bytearray(); remap = {}
    for i in keep:
        v = views[i]; s = v.get("byteOffset", 0); chunk = binary[s:s + v["byteLength"]]
        while len(new_bin) % 4: new_bin.append(0)
        v = dict(v); v["byteOffset"] = len(new_bin); new_bin += chunk; remap[i] = len(remap); views[i] = v
    j["bufferViews"] = [views[i] for i in keep]
    for a in j.get("accessors", []):
        if "bufferView" in a: a["bufferView"] = remap[a["bufferView"]]
    for im in j.get("images", []):
        if "bufferView" in im: im["bufferView"] = remap[im["bufferView"]]
    if j.get("buffers"): j["buffers"][0]["byteLength"] = len(new_bin)
    js = json.dumps(j, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    while len(new_bin) % 4: new_bin.append(0)
    out = struct.pack("<II", len(js), 0x4E4F534A) + js + (struct.pack("<II", len(new_bin), 0x004E4942) + bytes(new_bin) if new_bin else b"")
    open(dst, "wb").write(struct.pack("<III", 0x46546C67, 2, 12 + len(out)) + out)

def main():
    out = sys.argv[1]; folders = sys.argv[2:] or ["outdoor_ground", "dungeon_rooms", "town_rooms", "castle_rooms"]
    whole = folders == ["all"]; folders = ALL + ["outdoor_ground"] if whole else folders
    A = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")
    tex = os.path.join(out, "textures"); os.makedirs(tex, exist_ok=True); before = after = 0
    for f in folders:
        os.makedirs(os.path.join(out, f), exist_ok=True); files = sorted(glob.glob(os.path.join(A, f, "*.glb"))) if not (whole and f == "outdoor_ground") else [os.path.join(A, f, "Out%d.glb" % n) for n in GROUND]
        print("pack_rooms: %s, %d files" % (f, len(files)), flush=True)
        for s in files:
            d = os.path.join(out, f, os.path.basename(s)); pack(s, d, tex); before += os.path.getsize(s); after += os.path.getsize(d)
    for f, kinds in (("landscape", ("insel.bin", "insel.json", "insel.png", "insel.walk")), ("cavern", ("*.bin", "*.json")), ("landscape_kalva", ("*.bin", "*.json", "*.png")), ("outdoor_ground", [p + ".png" for p in PAINTS])) if whole else ():      # copied as they are
        os.makedirs(os.path.join(out, f), exist_ok=True); files = [s for k in kinds for s in glob.glob(os.path.join(A, f, k))]; print("pack_rooms: %s, %d files" % (f, len(files)), flush=True)
        for s in files: shutil.copyfile(s, os.path.join(out, f, os.path.basename(s)))
    t = sum(os.path.getsize(p) for p in glob.glob(os.path.join(tex, "*")))
    print("pack_rooms: %.0f MB before -> %.0f MB models + %.0f MB shared pictures = %.0f MB" % (before / 1e6, after / 1e6, t / 1e6, (after + t) / 1e6))

if __name__ == "__main__":
    main()
