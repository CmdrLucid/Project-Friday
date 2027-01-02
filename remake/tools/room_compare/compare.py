#!/usr/bin/env python3
"""compare.py NAME ROOM [ROOM ..]  -- inside rooms of the remake beside the picture of the original, in the same projection (2027-01-02, user: 'abgleich der karten .. abweichungen korrigieren, auch fehler, wenn man unter den boden schauen kann').
-> ~/Project-Friday-Test/lktest/NAME/bilder/v<ROOM>.png (original | remake, point for point the same size), r<ROOM>.png (from four sides, pink = one looks into the floor).  LOCAL, pictures of the game.
Runs invisible on a COPY of godot/ (the working folder as it is now), cut off from controllers and saves, two at a time.  ROOMS=FOLDER another asset folder (models on trial).  LISTE=1: pieces with their boxes in runs/<ROOM>.log.  FLAGS="1.0 .." story flags.
SCRIPTS=FOLDER another copy of godot/ (when a second session is changing the working folder: a half-done script of theirs fails here)."""
import concurrent.futures as F, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.abspath(os.path.join(HERE, "..", "..", "godot")); TOOLS = os.path.abspath(os.path.join(HERE, ".."))
PY = os.path.expanduser("~/Project-Friday-Test/hdvenv/bin/python3")
try: from PIL import Image, ImageDraw
except ImportError: sys.exit(subprocess.run([PY, "-B"] + sys.argv).returncode)
def area(n):
    s = open(os.path.join(GODOT, "areas.gd")).read().split("PARTS")[0]
    for k, v in re.findall(r'"(\w+)": \[(\[\d+, \d+\](?:, \[\d+, \d+\])*)\]', s):
        if any(int(a) <= n <= int(b) for a, b in re.findall(r"\[(\d+), (\d+)\]", v)): return "areas/" + k + ".gd"
    return "dungeon.gd"
def one(n, T):
    o = "%s/originals/%d.png" % (T, n)
    if not os.path.exists(o): subprocess.run([sys.executable, "-B", os.path.join(TOOLS, "orig_room.py"), str(n)], env=dict(os.environ, LANDSTALKER_REMAKE_DATA=T), capture_output=True)
    d, s = "%s/runs/d%d" % (T, n), "%s/runs/s%d" % (T, n); os.makedirs(d, exist_ok=True); os.makedirs(s, exist_ok=True); scene = "view_%s" % os.path.basename(area(n))[:-3]
    e = dict(os.environ, OUTDIR=T + "/bilder", LANDSTALKER_GODOT_AREAS="1", LANDSTALKER_GODOT_DUN=str(n), LANDSTALKER_GODOT_FLAT="0", LANDSTALKER_GODOT_CACHE=T + "/runs/cache", LANDSTALKER_REMAKE_DATA=d, LANDSTALKER_GODOT_SAVES=s, LANDSTALKER_GODOT_MODS="/nowhere", LANDSTALKER_GODOT_FLAGS=os.environ.get("FLAGS", ""))
    if os.environ.get("ROOMS"): e["LANDSTALKER_REMAKE_ASSETS"] = os.environ["ROOMS"]
    with open("%s/runs/%d.log" % (T, n), "w") as log:
        subprocess.run([sys.executable, os.path.join(TOOLS, "slot.py"), "headless", "timeout", "150", "gamescope", "--backend", "headless", "-W", "640", "-H", "400", "-r", "999", "--", "bwrap", "--dev-bind", "/", "/", "--tmpfs", "/dev/input", "--bind", T + "/godot", GODOT,
                        "env", "SDL_JOYSTICK_HIDAPI=0", "timeout", "120", os.path.expanduser("~/.local/bin/godot"), "--path", ".", "--audio-driver", "Dummy", "--fixed-fps", "60", "res://areas/%s.tscn" % scene], cwd=GODOT, env=e, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    l = open("%s/runs/%d.log" % (T, n)).read(); m = re.search(r"SIZE \d+ U \[([\d.-]+), ([\d.-]+)\] V \[([\d.-]+), ([\d.-]+)\]", l); bad = len(re.findall("SCRIPT ERR|Parse Error", l))
    if not m: return "%d: NO PICTURE, %d errors" % (n, bad)
    try: return "%d: %s, %d errors" % (n, sheet(n, T, *map(float, m.groups())), bad)
    except OSError as x: return "%d: %s" % (n, x)
def sheet(n, T, u0, u1, v0, v1):
    o = Image.open("%s/originals/%d.png" % (T, n)).convert("RGBA"); k = Image.new("RGBA", o.size, (0, 0, 0, 255)); k.alpha_composite(o); o = k.convert("RGB").crop((int(u0), int(v0), int(u1), int(v1))); w, h = o.size
    o = o.resize((2 * w, 2 * h), 0); r = Image.open("%s/bilder/%d_o.png" % (T, n)).convert("RGB").resize((2 * w, 2 * h), Image.LANCZOS); s = Image.new("RGB", (4 * w, 2 * h)); s.paste(o, (0, 0)); s.paste(r, (2 * w, 0)); ImageDraw.Draw(s).text((8, 8), str(n), fill="yellow"); s.thumbnail((2000, 2000)); s.save("%s/bilder/v%d.png" % (T, n))
    q = Image.new("RGB", (1400, 1000)); pink = 0
    for i in range(4):
        a = Image.open("%s/bilder/%d_b%d.png" % (T, n, i)).convert("RGB").resize((700, 500)); pink += sum(c for c, p in a.getcolors(1 << 20) if p[0] > 200 and p[1] < 60 and p[2] > 150); q.paste(a, (i % 2 * 700, i // 2 * 500))
    q.save("%s/bilder/r%d.png" % (T, n)); return "%d x %d units, pink %d" % (w, h, pink)
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    T = os.path.expanduser("~/Project-Friday-Test/lktest/" + sys.argv[1]); L = [int(a) for a in sys.argv[2:]]; os.makedirs(T + "/bilder", exist_ok=True); os.makedirs(T + "/runs", exist_ok=True)
    shutil.copytree(os.environ.get("SCRIPTS") or GODOT, T + "/godot", dirs_exist_ok=True)
    for a in {area(n) for n in L}:
        k = "view_%s" % os.path.basename(a)[:-3]; open("%s/godot/areas/%s.gd" % (T, k), "w").write(open(HERE + "/view.gd").read().replace("AREA", a, 1))
        open("%s/godot/areas/%s.tscn" % (T, k), "w").write('[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://areas/%s.gd" id="1"]\n[node name="Dungeon" type="Node3D"]\nscript = ExtResource("1")\n' % k)
    with F.ThreadPoolExecutor(2) as x:
        for t in x.map(lambda n: one(n, T), L): print(t, flush=True)
