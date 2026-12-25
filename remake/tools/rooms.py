#!/usr/bin/env python3
"""rooms.py freeze N [N ...] | install [--force] | check : the ROOM FILES of the remake (user 2026-12-25: 'oeffentlich ins Repo').

The ROM seeds a room once (tools/outdoor_room.py, room_cells.py, ...); `freeze` takes the result into remake/rooms/, and from then on that file is
the room: it is edited there (no more exceptions in outdoor_room.py EXTRA) and the tools build from it.  `install` copies remake/rooms/ to the local
asset folder (~/.landstalker_remake/assets/rooms or LANDSTALKER_REMAKE_ASSETS/rooms), where the Blender recipes and Godot read it; `check` compares.
Kinds (one file each): out<N>.json (an outdoor room: ground, items, exits, people places), room<N>_cells.json (its walk map), dun<N>.json (an inside room WITHOUT the programs of its things:
tools/dungeon_room.py reads them from the ROM and joins them by the number i of the thing, rooms.merge).
NEVER in these files: behaviour programs of the original, texts, music, sounds (the player's own ROM gives them; CLAUDE.md).
The files are written one cell / one thing per line, so a change shows as a change of that line in git."""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GIT = os.path.join(HERE, "..", "rooms")
LOCAL = os.path.join(os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets"), "rooms")
KINDS = ("out%d.json", "room%d_cells.json", "dun%d.json")
ROM_THING = ("prog", "beh")      # an inside room (dun<N>.json): the behaviour program of each thing comes from the player's ROM, the rest (cells, walls, exits, props, where each thing stands) is ours
NO = ("prog", "beh", "program", "lines", "text")        # keys that would carry programs or texts of the original: refused

def dump(d):
    """keys in their order, a list of small lists = one per line"""
    out = ["{"]
    keys = list(d)
    for i, k in enumerate(keys):
        v = d[k]; end = "," if i < len(keys) - 1 else ""
        if isinstance(v, list) and v and all(isinstance(q, (list, dict)) for q in v):
            out.append("  %s: [" % json.dumps(k))
            out += ["    %s%s" % (json.dumps(q, separators=(",", ":")), "," if j < len(v) - 1 else "") for j, q in enumerate(v)]
            out.append("  ]%s" % end)
        else:
            out.append("  %s: %s%s" % (json.dumps(k), json.dumps(v, separators=(",", ":")), end))
    out.append("}")
    return "\n".join(out) + "\n"

def guard(d, name):
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in NO and k != "lines":   # talk keeps the NUMBERS of the lines (references into the player's ROM), never their text
                    sys.exit("rooms: %s carries '%s' (a program or text of the original): not into git" % (name, k))
                walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(d)
    for e in d.get("talk", {}).values() if isinstance(d.get("talk"), dict) else []:
        for v in (e.values() if isinstance(e, dict) else []):
            if isinstance(v, dict):
                for q in v.get("lines", []):
                    if not (isinstance(q, str) and len(q) <= 4): sys.exit("rooms: %s: talk lines must be line numbers" % name)

def strip(d):
    """an inside room without what the ROM gives (programs)"""
    if "things" in d: d = dict(d, things=[{k: v for k, v in t.items() if k not in ROM_THING} for t in d["things"]])
    return d

def merge(ours, rom):
    """our inside room + the programs of its things out of the ROM (by the number i; a thing of our own without one stands still)"""
    by = {t.get("i"): t for t in rom.get("things", [])}; d = json.loads(json.dumps(ours))
    for t in d.get("things", []):
        q = by.get(t.get("i"), {})
        for k in ROM_THING: t[k] = q.get(k, [["Pause", 0]] if k == "prog" else 0)
    return d

def freeze(rooms):
    os.makedirs(GIT, exist_ok=True)
    for n in rooms:
        found = 0
        for k in KINDS:
            src = os.path.join(LOCAL, k % n)
            if not os.path.exists(src): continue
            d = strip(json.load(open(src))); guard(d, k % n)
            open(os.path.join(GIT, k % n), "w").write(dump(d)); found += 1
        print("rooms: froze %d (%d files)" % (n, found) if found else "rooms: %d has no local files (seed it first: outdoor_room.py / room_cells.py)" % n)

def install(force):
    os.makedirs(LOCAL, exist_ok=True); n = 0
    for f in sorted(os.listdir(GIT)):
        if not f.endswith(".json"): continue
        src, dst = os.path.join(GIT, f), os.path.join(LOCAL, f)
        if f.startswith("dun"):                # the programs stay those of the ROM: joined with the local file (made by tools/dungeon_room.py)
            if not os.path.exists(dst): print("rooms: %s: run tools/dungeon_room.py %s first (programs from the ROM)" % (f, f[3:-5])); continue
            m = merge(json.load(open(src)), json.load(open(dst)))
            if m != json.load(open(dst)): json.dump(m, open(dst, "w")); n += 1
            continue
        if os.path.exists(dst) and json.load(open(dst)) == json.load(open(src)): continue
        shutil.copyfile(src, dst); n += 1
    print("rooms: install, %d files copied to %s" % (n, LOCAL))

def check():
    bad = 0
    for f in sorted(os.listdir(GIT)):
        if not f.endswith(".json"): continue
        dst = os.path.join(LOCAL, f)
        if not os.path.exists(dst) or strip(json.load(open(dst))) != json.load(open(os.path.join(GIT, f))): print("rooms: differs: %s" % f); bad += 1
    print("rooms: check, %d differ" % bad); return bad

def may_write(n, kind="out%d.json"):
    """for the seed tools: False = this room is ours now (remake/rooms), the ROM does not overwrite it; LANDSTALKER_SEED=1 or --seed seeds it again"""
    if not frozen(n, kind) or os.environ.get("LANDSTALKER_SEED") or "--seed" in sys.argv: return True      # LANDSTALKER_SEED=1: build a room of ours again from the ROM (overwrites the local file; remake/rooms stays until rooms.py freeze)
    print("rooms: %s is a room file of ours (remake/rooms): not overwritten from the ROM (LANDSTALKER_SEED=1 to seed it again)" % (kind % n)); return False

def frozen(n, kind="out%d.json"):
    """for the seed tools: True = this room is ours now, do not overwrite it from the ROM"""
    return os.path.exists(os.path.join(GIT, kind % n))

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "freeze": freeze([int(x) for x in a[1:]])
    elif a[0] == "install": install("--force" in a)
    elif a[0] == "check": sys.exit(1 if check() else 0)
    else: sys.exit(__doc__)
