"""player_game.py -- the classic game as a recording machine for the tools of the remake (game_music.py, intro_tracks.py), the same on every computer: no save, no recording and no setting of anybody is needed.
    BIN, ROM, ASSETS   the built game, the player's ROM, the folder of the remake's local data (LANDSTALKER_BIN, R_ROM, LANDSTALKER_REMAKE_ASSETS set others)
    env(save, keys, ...)   the environment of a run: own songs off, title screen without the choice Classic / Remake (since LK_TPICK v2 START does nothing there until one is picked: every older key script stood still at the title, 2026-12-25)
    blank_save(path)   a save of our own in slot 1: church of Massan's neighbour town (room 613), no story flag, no item; the file itself is made by the game (first start without a save), at its file select, only the slot is filled in (layout: landstalker/docs/FORMATS.md 'Slot layout')
    LOAD_KEYS   input script that loads slot 1 (game loop runs from about frame 400)"""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "landstalker"))
BIN = os.environ.get("LANDSTALKER_BIN") or os.path.join(ROOT, "build", "landstalker.exe" if os.name == "nt" else "landstalker")      # LANDSTALKER_BIN = the built game the remake's tools record from (default landstalker/build)
ROM = os.environ.get("R_ROM") or os.path.expanduser("~/Documents/NonSteamGames/landstalker/landstalker.md")
ASSETS = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")
LOAD_KEYS = "0 0000\n53 0080\n92 0000\n117 0080\n130 0000\n140 0080\n147 0000\n223 0040\n229 0000\n245 0040\n253 0000\n261 0040\n268 0000\n"
SLOT, STEP = 0x31, 2      # file offset of slot 1, its bytes lie on every second place

def env(save, keys, **more):
    e = dict(os.environ, LANDSTALKER_REMAKE_START="0", LANDSTALKER_MUSICMOD=os.environ.get("R_OWN_SONGS", "0"), LANDSTALKER_SAVE=save, GENRECOMP_INPUTSCRIPT=keys, LANDSTALKER_OWN=os.environ.get("LANDSTALKER_OWN", "0"))      # OWN=0: without our own drawing of the map, 70 % of the time and nobody looks (2026-12-27: five times as fast, the sound the same to the bit)
    if not keys: e.pop("GENRECOMP_INPUTSCRIPT")
    for k in ("LANDSTALKER_WARP", "LANDSTALKER_WARP_AT", "LANDSTALKER_POKE", "LANDSTALKER_WAV"): e.pop(k, None)
    e.update({k: str(v) for k, v in more.items()}); return e
def run(frames, e, rom=None, args=()):
    r = subprocess.run([BIN, "--headless", "--frames", str(frames), *args, rom or ROM], env=e, capture_output=True, text=True, errors="replace")
    if r.returncode: raise SystemExit("player_game: the game stopped with code %d\n%s" % (r.returncode, (r.stdout + r.stderr)[-800:]))
    return r.stdout + r.stderr
def blank_save(path):
    if os.path.exists(path): os.remove(path)
    keys = path + ".keys"; open(keys, "w").write(LOAD_KEYS); run(600, env(path, keys)); os.remove(keys)
    if not os.path.exists(path): raise SystemExit("player_game: the game made no save file: " + path)
    b = bytearray(open(path, "rb").read()); s = bytearray(0x400); w = lambda k, v: s.__setitem__(slice(k, k + 2), v.to_bytes(2, "big"))
    s[160:163] = bytes([0x1B, 0x1C, 0xC8]); w(163, 613); w(165, 0); w(167, 0); w(169, 0x0400); w(171, 0); w(173, 0x0400)      # place, room, gold, hearts, most hearts
    s[0x3FF] = sum(s[:0x3FF]) & 255
    for k, v in enumerate(s): b[SLOT + STEP * k] = v
    open(path, "wb").write(b); return path
