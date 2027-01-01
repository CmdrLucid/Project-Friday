#!/usr/bin/env python3
"""build_apply.py FILE | restore ROOM  -- what the Build Mode of the remake (godot/build_mode.gd, menu Options) has changed goes into the room files and into the land (user 2027-01-01: small changes, heights above all, by himself).

FILE = what the game wrote: {"room": N, "ground": [[x, y, kind, height]], "cells": [[x, y, height, shut]], "items": [{"i": number in the room file or -1, "was": the old entry, "now": the new entry or null}]}; heights in steps of 16.
Steps: old files to DATA/build_mode/backup/<time>_<room>/ -> room files remake/rooms (rooms.py dump, as every tool writes them) -> edges and steps (terraces.py) -> rooms.py install -> land.sh ROOM (only the land round this room, about a minute).
`restore ROOM` takes the newest backup of the room back and builds again.  A step that fails takes the old files back.  How far it is: DATA/build_mode/status.json {"state": working / done / failed, "text", "room"}, read by the game.
Nothing goes into git by itself: the room files are changed in the working copy, like after any other tool."""
import json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import rooms
DATA = os.environ.get("LANDSTALKER_REMAKE_DATA") or os.path.expanduser("~/.landstalker_remake"); B = os.path.join(DATA, "build_mode"); SAFE = os.path.join(B, "backup")
PY = os.path.expanduser("~/Project-Friday-Test/hdvenv/bin/python3"); PY = PY if os.path.exists(PY) else sys.executable
MADE = [os.path.join(HERE, "..", "godot", "rooms", f) for f in ("terraces.json", "jump_steps.json", "edges.json", "maze_hedges.json")]      # written by terraces.py


def files(n):
    return [os.path.join(rooms.GIT, "out%d.json" % n), os.path.join(rooms.GIT, "room%d_cells.json" % n)]


def tell(state, text, n):
    os.makedirs(B, exist_ok=True); p = os.path.join(B, "status.json")
    json.dump({"state": state, "text": text, "room": n, "time": time.time()}, open(p + ".new", "w")); os.replace(p + ".new", p); print("build: %s: %s" % (state, text), flush=True)


def keep(n):
    d = os.path.join(SAFE, "%s_%d" % (time.strftime("%Y%m%d_%H%M%S"), n)); os.makedirs(d)
    for f in files(n): shutil.copy2(f, d)
    return d


def change(n, e):
    """the changes into the two files of the room; raises ValueError when the room file is not the one the game has read"""
    fo, fc = files(n); d, c = json.load(open(fo)), json.load(open(fc)); num = lambda v: int(v) if float(v).is_integer() else round(float(v), 3)
    ground = {(int(x), int(y)): (k, num(h)) for x, y, k, h in e.get("ground", [])}; old = {(q[0], q[1]): q[3] for q in d["ground"]}
    for q in d["ground"]:
        if (q[0], q[1]) in ground: q[2], q[3] = ground[q[0], q[1]]
    block = {(q[0], q[1]) for q in d.get("block", [])} | {p for p, (_, h) in ground.items() if p in old and old[p] != h}
    if block: d["block"] = [list(p) for p in sorted(block)]      # laid by hand: stands as a block (terraces.py)
    for key in ("way", "extra_cells", "soft"):      # the same cells in the other lists
        for q in d.get(key, []):
            p = (q[0], q[1])
            if p in ground and p in old and q[2] == old[p]: q[2] = ground[p][1]
    cells = {(int(x), int(y)): (num(h), int(shut)) for x, y, h, shut in e.get("cells", [])}; seen = set()
    for q in c["cells"]:
        if (q[0], q[1]) in cells: q[2], q[3] = cells[q[0], q[1]]; seen.add((q[0], q[1]))
    items, new, gone = d["items"], [], set()
    for i in e.get("items", []):
        now = i["now"] and [i["now"][0]] + [num(v) for v in i["now"][1:]]
        if i["i"] < 0: new.append(now); continue
        k = int(i["i"]); was = items[k] if k < len(items) else None
        if was is None or was[0] != i["was"][0] or any(abs(a - b) > .01 for a, b in zip(was[1:4], i["was"][1:4])): raise ValueError("the room file was changed by somebody else meanwhile")
        if now: items[k] = now
        else: gone.add(k)
    d["items"] = [q for k, q in enumerate(items) if k not in gone] + [q for q in new if q]
    for p in d.get("people", []):      # who stands on a cell goes up and down with it
        q = (int(p[1] // 16), int(p[2] // 16))
        if q in ground and q in old and isinstance(p[3], (int, float)): p[3] = num(p[3] + 16 * (ground[q][1] - old[q]))
    rooms.guard(d, os.path.basename(fo))
    for f, v in ((fo, d), (fc, c)): open(f + ".new", "w").write(rooms.dump(v)); os.replace(f + ".new", f)
    print("build: room %d: %d cells of ground, %d cells to walk on, %d things changed" % (n, len(ground), len(seen), len(e.get("items", []))))


def run(what, cmd, n):
    tell("working", what, n); r = subprocess.run(cmd, cwd=os.path.join(HERE, ".."), capture_output=True, text=True); print((r.stdout + r.stderr)[-3000:])
    if r.returncode: raise RuntimeError("%s: %s" % (what, ((r.stderr or r.stdout).strip().splitlines() or ["?"])[-1][:120]))


def build(n):
    run("Edges and steps", [PY, "-B", "tools/terraces.py"], n); run("Room files", [sys.executable, "tools/rooms.py", "install"], n); run("Building the land", ["bash", "tools/land.sh", str(n)], n)


def main():
    if sys.argv[1] == "restore":
        n = int(sys.argv[2]); l = sorted(f for f in os.listdir(SAFE) if f.endswith("_%d" % n)) if os.path.isdir(SAFE) else []
        if not l: tell("failed", "Nothing saved for room %d" % n, n); return 1
        for f in files(n): shutil.copy2(os.path.join(SAFE, l[-1], os.path.basename(f)), f)
        os.rename(os.path.join(SAFE, l[-1]), os.path.join(SAFE, l[-1] + ".used"))
        try: build(n)
        except Exception as x: tell("failed", str(x), n); return 1
        tell("done", "Room %d is as before" % n, n); return 0
    e = json.load(open(sys.argv[1])); n = int(e["room"]); safe = keep(n); made = {p: open(p).read() for p in MADE if os.path.exists(p)}
    try: change(n, e); build(n)
    except Exception as x:
        for f in files(n): shutil.copy2(os.path.join(safe, os.path.basename(f)), f)
        for p, t in made.items(): open(p, "w").write(t)
        shutil.rmtree(safe); subprocess.run([sys.executable, "tools/rooms.py", "install"], cwd=os.path.join(HERE, "..")); tell("failed", str(x), n); return 1
    used = sorted(f for f in os.listdir(SAFE))      # the newest 60 are kept
    for f in used[:-60]: shutil.rmtree(os.path.join(SAFE, f))
    tell("done", "Room %d is built" % n, n); return 0


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    sys.exit(main())
