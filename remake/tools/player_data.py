#!/usr/bin/env python3
"""player_data.py [STEP ...] [--force]  -- everything the 3D remake needs FROM THE PLAYER'S ROM, in one go (user 2026-12-24 / 25: the remake for other players, Linux and Windows).
Writes into the asset folder (LANDSTALKER_REMAKE_ASSETS, default ~/.landstalker_remake/assets), next to our models: rooms/ music/ sounds/ font/.  Needs: the ROM (R_ROM), the built classic game (LANDSTALKER_BIN), python with numpy.
No Blender, no save, no recording of anybody.  The rooms themselves are OURS (remake/rooms, godot/rooms); the ROM gives programs, texts (numbers of the lines), letters, sounds and music.
Steps: rooms  dungeons  duel  story  font  sounds  music  intro.  A finished step is remembered (<assets>/player_data.json: ROM + the tools it was made with) and skipped the next time.
Prints 'progress <percent> <text>' lines for the starter (landstalker/firstrun.py)."""
import hashlib, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import player_game as G
GIT = os.path.join(HERE, "..", "rooms"); AREAS = ["kerker", "thieves", "klein", "tibor"]      # areas with a story file of their own (story_rooms.py --area; read by godot/acts.gd)
def duns(): return sorted(int(m[1]) for m in (re.match(r"dun(\d+)\.json$", f) for f in os.listdir(GIT)) if m)
STEPS = [      # name, percent when it starts, text, commands, files whose change makes it again
    ("rooms", 0, "Rooms", [["rooms.py", "install"]], ["rooms.py", "../rooms"]),
    ("dungeons", 2, "Caves, shrines and dungeons", None, ["dungeon_room.py", "rooms.py", "../rooms", "../lib/areas"]),
    ("duel", 29, "Fahl's hall", [["duel_room.py"]], ["duel_room.py", "dungeon_room.py", "../godot/rooms/room676.json"]),
    ("story", 30, "Story", [["story_rooms.py"]] + [["story_rooms.py", "--area", a] for a in AREAS], ["story_rooms.py", "room_talk.py", "dungeon_room.py", "furnish.py", "../rooms", "../lib/areas"]),
    ("font", 40, "Letters", [["game_font.py"]], ["game_font.py"]),
    ("sounds", 41, "Sounds", [["game_sounds.py"]], ["game_sounds.py", "player_game.py"]),
    ("music", 45, "Music (some minutes)", [["game_music.py"]], ["game_music.py", "player_game.py"]),
    ("intro", 85, "Opening", [["intro_tracks.py"]], ["intro_tracks.py", "player_game.py", "../godot/intro.gd"])]
def key(files):
    h = hashlib.sha1(open(G.ROM, "rb").read())
    for f in files:
        p = os.path.join(HERE, f)
        for q in ([p] if os.path.isfile(p) else sorted(os.path.join(p, x) for x in os.listdir(p) if x.endswith((".py", ".json")))): h.update(open(q, "rb").read())
    return h.hexdigest()
def main():
    want = [a for a in sys.argv[1:] if not a.startswith("-")]; force = "--force" in sys.argv; os.makedirs(G.ASSETS, exist_ok=True); note = os.path.join(G.ASSETS, "player_data.json"); done = json.load(open(note)) if os.path.exists(note) else {}
    env = dict(os.environ, LANDSTALKER_REMAKE_ASSETS=G.ASSETS, R_ROM=G.ROM, LANDSTALKER_BIN=G.BIN, PYTHONHASHSEED="0", PYTHONUTF8="1")      # the hash seed at once: the tools restart themselves without it, which loses the exit code on Windows
    for f in (G.ROM, G.BIN):
        if not os.path.isfile(f): sys.exit("player_data: not found: " + f)
    if set(want) - {s[0] for s in STEPS}: sys.exit(__doc__)
    for name, pct, text, cmds, files in STEPS:
        if want and name not in want: continue
        k = key(files)
        if done.get(name) == k and not force: print("player_data: %s is there" % name, flush=True); continue
        print("progress %d %s ..." % (pct, text), flush=True); t = time.time()
        for c in cmds or [["dungeon_room.py"] + [str(n) for n in duns()]]:
            if subprocess.call([sys.executable, os.path.join(HERE, c[0])] + c[1:], env=env): sys.exit("player_data: %s failed" % " ".join(c)[:80])
        done[name] = k; json.dump(done, open(note, "w"), indent=1); print("player_data: %s done in %d s" % (name, time.time() - t), flush=True)
    print("progress 100 Done", flush=True)
if __name__ == "__main__": main()
