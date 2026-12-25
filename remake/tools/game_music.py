#!/usr/bin/env python3
"""game_music.py [PIECE=ROOM:x,y,z ...] -- records pieces of the original music for the Godot front end from the user's own build + ROM (LOCAL ONLY, never in git): ~/.landstalker_remake/assets/music/<sound id>.wav + music.json.

How: the recompiled game runs headless with the effects muted (LANDSTALKER_VOL_SFX=0), a save is loaded by an input script, the test aid LANDSTALKER_WARP puts Nigel into a quiet room where the piece plays,
LANDSTALKER_WAV captures the output.  Then the loop is measured: the shift at which the recording equals itself; the file holds the start of the piece + one round, loop points in samples.
Which piece a room plays: LoadRoomMusic $0029E8: RoomMusicLUT $002A32 [room music byte & $1F]; the shrines (0..30, 174..182) = 1 -> $03 SND_MusicCave.
Needs R_SAVE (a .srm with a game in slot 1) and R_KEYS (input script that loads it), default: the pair used in the tests."""
# R_OWN_SONGS=1 records with the own songs of the Mods folder (LANDSTALKER_MUSICMOD); default 0 = the original music, as a player gets it (user 2026-12-25)
import json, os, subprocess, sys, wave
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "landstalker"); ROM = os.path.expanduser("~/Documents/NonSteamGames/landstalker/landstalker.md")
K = os.path.expanduser("~/Project-Friday-Test/lktest/schreine/arbeit/klassik/"); SAVE, KEYS = os.environ.get("R_SAVE", K + "test.srm"), os.environ.get("R_KEYS", K + "laden.txt"); OUT = os.path.expanduser("~/.landstalker_remake/assets/music"); RATE = 44100
# sound id -> warp (game cells = cells of our maps + 12): a room without enemies; behind "|" bytes of RAM set before (LANDSTALKER_POKE frame:address:or:and): Gumi plays $23 until flag 2.5 (Fara is free) is set, then $24
PLACES = {3: "10:28.0,28.0,2", 0x13: "424:37.0,22.0,0", 0x21: "597:27.0,30.0,0", 0x23: "606:19.0,20.0,0|860:FF1002:00:DF", 0x24: "606:19.0,20.0,0|860:FF1002:20:FF", 0x25: "73:21.0,28.0,0"}      # $25 the castle
ONCE = {0x2C}      # has an end (83 s, as long as Ludwig's 18 rounds at the piano): cut from where it begins to where it is silent, no round; found 2026-12-24 (looked silent because the search for a round starts later)
SCENE = {0x2C: 0, 0x16: 0, 0x28: 0}      # pieces that only scenes play (the pianist at the banquet, Kayla, Friday at night): a copy of the ROM in the scratch folder plays them in room 73 instead of the castle's own (RoomMusicLUT entry 0)

def record(place, frames, tmp, sid=0):
    place, _, poke = place.partition("|")
    env = dict(os.environ, LANDSTALKER_MUSICMOD=os.environ.get("R_OWN_SONGS", "0"), LANDSTALKER_SAVE=tmp + ".srm", GENRECOMP_INPUTSCRIPT=KEYS, LANDSTALKER_WARP=place, LANDSTALKER_VOL_SFX="0", LANDSTALKER_VOL_MUSIC="100", LANDSTALKER_WAV=tmp)
    if poke: env["LANDSTALKER_POKE"] = poke
    open(tmp + ".srm", "wb").write(open(SAVE, "rb").read())
    rom = ROM
    if sid in SCENE: rom = tmp + ".md"; b = bytearray(open(ROM, "rb").read()); b[0x2A32 + SCENE[sid]] = sid; open(rom, "wb").write(b)
    log = subprocess.run([os.path.join(ROOT, "build", "landstalker"), "--headless", "--frames", str(frames), rom], env=env, capture_output=True, text=True, errors="replace"); room = place.split(":")[0]
    if ("-> room %s " % room) not in log.stdout + log.stderr: sys.exit("game_music: the warp to room %s did not happen" % room)
    w = wave.open(tmp); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).copy(); os.remove(tmp); os.remove(tmp + ".srm"); [os.remove(tmp + ".md") for _ in (1,) if os.path.exists(tmp + ".md")]; return a
def period(a):
    """length of one round in samples: best shift of a stretch from the middle, coarse on the loudness curve, then to the sample"""
    m = a.astype(np.float64).mean(1); n = len(m); ref0 = n // 3; L = 12 * RATE; h = 64; e = m[:n // h * h].reshape(-1, h); c = e.mean(1); r = c[ref0 // h:(ref0 + L) // h]; r = r - r.mean(); N = 1 << (len(c) + len(r)).bit_length()
    x = np.fft.irfft(np.fft.rfft(c, N) * np.conj(np.fft.rfft(r, N)), N)[:len(c) - len(r)]; s2 = np.convolve(c ** 2, np.ones(len(r)), "valid")[:len(x)]; x = x / np.sqrt(np.maximum(s2 * (r ** 2).sum(), 1)); at = ref0 // h; later = np.arange(len(x)) > at + 8 * RATE // h; best = x[later].max(); k = int(np.nonzero(later & (x > best - .02))[0][0]); k = max(range(k, min(k + 400, len(x))), key=lambda i: x[i])
    R = m[ref0:ref0 + 4 * RATE]; score = []; base = k * h - at * h
    for d in range(base - 3 * h, base + 3 * h): q = m[ref0 + d:ref0 + d + 4 * RATE]; score.append((np.dot(R, q) / np.sqrt(np.dot(R, R) * np.dot(q, q)), d))
    return max(score) + (best,)
def main():
    places = {k: v for k, v in {**PLACES, **{q: PLACES[0x25] for q in SCENE}}.items() if not os.environ.get("ONLY") or str(k) in os.environ["ONLY"].split(",")}; places.update({int(a.split("=")[0], 0): a.split("=")[1] for a in sys.argv[1:]}); os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, "music.json"); book = json.load(open(p)) if os.path.exists(p) else {}
    for sid, place in places.items():
        print("game_music: $%02X recorded in %s (about 2 minutes) ..." % (sid, place), flush=True); a = record(place, int(os.environ.get("R_FRAMES", 16000)), os.path.join(OUT, "tmp.wav"), sid); fr = RATE / 60; start = int((920 if sid in ONCE else 980) * fr); a = a[start:]; loud = np.nonzero(np.abs(a).max(1) > 60)[0][0]; a = a[loud:]
        if sid in ONCE:
            end = np.nonzero(np.abs(a).max(1) > 30)[0][-1] + RATE // 2; out = a[:end].astype(np.float64); out[:1300] *= np.linspace(0, 1, 1300)[:, None]; out = (out * min(26000 / max(np.abs(out).max(), 1), 4.0)).astype(np.int16)
            with wave.open(os.path.join(OUT, "%d.wav" % sid), "wb") as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(RATE); o.writeframes(out.tobytes())
            book[str(sid)] = {"file": "%d.wav" % sid, "loop_begin": 0, "loop_end": 0, "once": True, "seconds": round(end / RATE, 2)}; json.dump(book, open(p, "w"), indent=1); print("game_music: -> %d.wav, once, %.1f s" % (sid, end / RATE)); continue
        same, d, rough = period(a); print("game_music: one round %.3f s, equality %.4f (coarse %.3f)" % (d / RATE, same, rough))
        if same < .8: print("game_music: $%02X NOT written: no round found, the piece is longer than a third of the recording (R_FRAMES=30000)" % sid); continue
        b = int(4 * RATE); m = a.astype(float).mean(1)      # the round starts 4 s in, so the fade of the room change is over; a short cross fade hides the last difference
        out = a[:b + d].astype(np.float64); n = 1024; f = np.linspace(0, 1, n)[:, None]; out[-n:] = out[-n:] * (1 - f) + a[b - n:b] * f; gain = 26000 / max(np.abs(out).max(), 1); out = (out * min(gain, 4.0)).astype(np.int16)
        with wave.open(os.path.join(OUT, "%d.wav" % sid), "wb") as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(RATE); o.writeframes(out.tobytes())
        book[str(sid)] = {"file": "%d.wav" % sid, "loop_begin": b, "loop_end": b + d, "seconds": round((b + d) / RATE, 2)}; json.dump(book, open(p, "w"), indent=1); print("game_music: -> %s/%d.wav, %.1f s, %.1f MB, louder x %.2f" % (OUT, sid, (b + d) / RATE, len(out) * 4 / 1e6, min(gain, 4.0)))
if __name__ == "__main__": main()
