#!/usr/bin/env python3
"""slot.py KIND COMMAND ... : runs a heavy command as soon as a place is free, so that several sessions on one Steam Deck do not choke each other (2026-12-24).
KIND: blender = two at a time (0.5 to 2 GB each, 10 to 20 s per room), godot = one (graphics), game = one (the recompiled game), land = one (landscape.py, 1 to 3 GB), headless = three (godot --headless).   Exit code = that of the command.   build_asset.py takes a blender place by itself."""
import fcntl, os, subprocess, sys, time
PLACES = {"blender": 2, "godot": 1, "game": 1, "land": 1, "headless": 3}; DIR = os.path.expanduser("~/.landstalker_remake/build")
def take(kind):
    """waits for a place; keep the returned file open as long as it is needed (a killed process gives it back by itself)"""
    os.makedirs(DIR, exist_ok=True); t = time.time(); told = False
    while True:
        for k in range(PLACES[kind]):
            f = open(os.path.join(DIR, "slot_%s_%d" % (kind, k)), "w")
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return f
            except OSError: f.close()
        if not told and time.time() - t > 5: told = True; print("slot: waiting for a place (%s)" % kind, file=sys.stderr, flush=True)
        time.sleep(1)
if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in PLACES: sys.exit(__doc__)
    f = take(sys.argv[1]); sys.exit(subprocess.run(["nice"] + sys.argv[2:]).returncode)
