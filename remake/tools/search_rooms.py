#!/usr/bin/env python3
"""search_rooms.py room|dun|out [late] [N,N,..]: a robot walks about at random in every room and reports what a player would see as a fault (user 2026-12-27: 'teste selbst'): UNSEEN = a platform, crate .. without a picture, HIDDEN = an enemy
that fights and is not seen, OUTSIDE = somebody beyond the floor of the room (many wait there for their scene, that is right), HIGH = somebody hangs in the air, script errors, missing models, led ways that failed.
Result: R_OUT/search_<kind>.txt (default ~/Project-Friday-Test/lktest/suche).  late = with the flags of Mercator.  About 8 s a room, two at once (R_JOBS)."""
import concurrent.futures as cf, glob, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GD = os.path.join(HERE, "..", "godot"); OUT = os.environ.get("R_OUT") or os.path.expanduser("~/Project-Friday-Test/lktest/suche"); os.makedirs(OUT, exist_ok=True)
A = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets"); B = os.path.join(A, "rooms"); GODOT = os.environ.get("LANDSTALKER_GODOT") or os.path.expanduser("~/.local/bin/godot")
kind = sys.argv[1]; late = "late" in sys.argv; nr = lambda f: int(re.findall(r"\d+", os.path.basename(f))[0])
L = sorted(nr(f) for f in glob.glob({"dun": B + "/dun*.json", "room": GD + "/rooms/room*.json", "out": B + "/out*.json"}[kind])); only = [a for a in sys.argv[2:] if a[0].isdigit()]
if only: L = [int(x) for x in only[0].split(",")]
FLAGS = "2.0,2.1,0.0,2.2,2.3,2.4,2.5,4.2,4.4,2.6,4.3" + (",3.5,3.6,3.7,18.1,18.2,18.3,18.4,18.6,20.0,20.6" if late else "")
AREAS = open(os.path.join(GD, "areas.gd")).read().split("PARTS")[0]
def scene(n):
    for k, v in re.findall(r'"(\w+)": \[(\[\d+, \d+\](?:, \[\d+, \d+\])*)\]', AREAS):
        if any(int(a) <= n <= int(b) for a, b in re.findall(r"\[(\d+), (\d+)\]", v)): return "areas/%s.tscn" % k
    return "dungeon.tscn"
def one(n):
    d = os.path.join(OUT, "tmp_%s%d" % (kind, n)); os.makedirs(d, exist_ok=True); var, tscn = {"dun": ("DUN", scene(n)), "room": ("ROOM", "room.tscn"), "out": ("OUT", "route.tscn")}[kind]
    e = dict(os.environ, LANDSTALKER_GODOT_SCENETRACE="20", LANDSTALKER_GODOT_NO="again", LANDSTALKER_REMAKE_DATA=d, LANDSTALKER_GODOT_SAVES=d, LANDSTALKER_GODOT_MODS=d, LANDSTALKER_GODOT_FLAGS=FLAGS, LANDSTALKER_GODOT_ROBOT="god;wait:120;roam:300;end"); e["LANDSTALKER_GODOT_" + var] = str(n)
    q = subprocess.Popen([sys.executable, os.path.join(HERE, "slot.py"), "headless", "timeout", "150", GODOT, "--headless", "--path", GD, "res://" + tscn, "--disable-vsync", "--fixed-fps", "60"], env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)      # the limit counts from the free place on, and nothing stays behind
    t = q.communicate()[0].decode(errors="replace"); out = [] if q.returncode == 0 else ["not finished after 150 s"] if q.returncode == 124 else ["exit %d" % q.returncode]
    for k in ("UNSEEN", "HIDDEN", "OUTSIDE", "HIGH"):
        got = [l for l in t.splitlines() if l.startswith(k + " ")]; out += ["%s (%d x)" % (l[:120], len(got)) for l in sorted({re.sub(r" at \(.*", "", l) for l in got})[:4]]
    out += [l[:150] for l in dict.fromkeys(re.findall(r"(SCRIPT ERROR.*|Parse Error.*|led: no way.*|led: the scene.*|.*missing model.*|dungeon: missing.*)", t))][:5]
    subprocess.run(["rm", "-rf", d]); return n, out
if __name__ == "__main__":
    with open(os.path.join(OUT, "search_%s%s.txt" % (kind, "_late" if late else "")), "w") as f, cf.ThreadPoolExecutor(int(os.environ.get("R_JOBS", 2))) as x:
        for n, o in x.map(one, L): s = "%s %d%s" % (kind, n, "".join("\n   " + l for l in o) if o else " ok"); f.write(s + "\n"); f.flush(); print(s, flush=True)
