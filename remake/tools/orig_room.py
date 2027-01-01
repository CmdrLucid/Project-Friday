#!/usr/bin/env python3
"""orig_room.py ROOM  -- the whole picture of a room of the original, drawn from the player's own ROM, for the Build Mode of the remake (godot/build_mode.gd: laid over the remake to compare; user 2027-01-01).
Writes DATA/originals/<ROOM>.png (2368 x 1600, what the original leaves black is clear).  A pixel of it: U = x - y + 1184, V = (x + y) / 2 + 192 - z, x y z = units of the remake in that room.  LOCAL, never in git (a picture of the game)."""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import player_game as pg
PY = os.path.expanduser("~/Project-Friday-Test/hdvenv/bin/python3")
n = int(sys.argv[1]); D = os.path.join(os.environ.get("LANDSTALKER_REMAKE_DATA") or os.path.expanduser("~/.landstalker_remake"), "originals"); os.makedirs(D, exist_ok=True); out = os.path.join(D, "%d.png" % n)
try: from PIL import Image
except ImportError:
    if os.path.exists(PY) and sys.executable != PY: sys.exit(subprocess.run([PY, "-B", os.path.abspath(__file__), str(n)]).returncode)
    raise
with tempfile.TemporaryDirectory(dir=D) as t:
    subprocess.run([sys.executable, "-B", os.path.join(HERE, "rom_picture.py"), pg.ROM, str(n), "0", "0", "2368", "1600", t], check=True, capture_output=True)
    a = Image.open(os.path.join(t, "full.png")).convert("RGB"); m = a.convert("L").point(lambda v: 255 if v else 0); a = a.convert("RGBA"); a.putalpha(m); a.save(out + ".new.png"); os.replace(out + ".new.png", out)
print("orig_room: %d -> %s" % (n, out))
