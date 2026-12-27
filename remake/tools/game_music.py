#!/usr/bin/env python3
"""game_music.py [PIECE=ROOM:x,y,z ...] -- records pieces of the original music for the Godot front end from the user's own build + ROM (LOCAL ONLY, never in git): ~/.landstalker_remake/assets/music/<sound id>.wav + music.json.

How: the recompiled game runs headless with the effects muted (LANDSTALKER_VOL_SFX=0), a save is loaded by an input script, the test aid LANDSTALKER_WARP puts Nigel into a quiet room where the piece plays,
LANDSTALKER_WAV captures the output.  Then the loop is measured: the shift at which the recording equals itself; the file holds the start of the piece + one round, loop points in samples.
Which piece a room plays: LoadRoomMusic $0029E8: RoomMusicLUT $002A32 [room music byte & $1F]; the shrines (0..30, 174..182) = 1 -> $03 SND_MusicCave.
Needs only the built game and the ROM: the save and the keys that load it are our own (player_game.py; R_SAVE / R_KEYS set others).  R_JOBS recordings at once (default: half the processor cores), ONLY=1,2 = just these pieces."""
# R_OWN_SONGS=1 records with the own songs of the Mods folder (LANDSTALKER_MUSICMOD); default 0 = the original music, as a player gets it (user 2026-12-25)
import json, os, sys, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import player_game as G
OUT = os.path.join(G.ASSETS, "music"); RATE = 44100
# sound id -> warp (game cells = cells of our maps + 12): a room without enemies; behind "|" bytes of RAM set before (LANDSTALKER_POKE frame:address:or:and): Gumi plays $23 until flag 2.5 (Fara is free) is set, then $24
PLACES = {0x1D: "533:33.0,34.0,0", 3: "10:28.0,28.0,2", 0x13: "424:37.0,22.0,0", 0x21: "597:27.0,30.0,0", 0x23: "606:19.0,20.0,0|860:FF1002:00:DF", 0x24: "606:19.0,20.0,0|860:FF1002:20:FF", 0x25: "73:21.0,28.0,0"}      # $25 the castle, $1D the trees of Tibor and his sons
LONG = {0x28: 30000, 0x01: 30000, 0x0B: 2600, 0x0C: 2000}      # pieces whose round is longer than a third of 16000 pictures
ONCE = {0x2C, 0x1B, 0x0B, 0x0C}      # $1B the names at the end (195 s), $0B the duke comes, $0C a prize; $2C:
#     # has an end (83 s, as long as Ludwig's 18 rounds at the piano): cut from where it begins to where it is silent, no round; found 2026-12-24 (looked silent because the search for a round starts later)
SCENE = {0x2C: 0, 0x16: 0, 0x28: 0, 0x01: 0, 0x02: 0, 0x13: 0, 0x0A: 0, 0x12: 0, 0x14: 0, 0x15: 0, 0x22: 0, 0x26: 0, 0x27: 0, 0x29: 0, 0x2A: 0, 0x2B: 0, 0x1F: 0, 0x2F: 0, 0x2D: 0, 0x1B: 0, 0x0E: 0, 0x0B: 0, 0x0C: 0}      # pieces that only scenes play (the pianist at the banquet, Kayla, Friday at night) and the towns ($01) and dungeons ($02), whose rooms are not quiet: a copy of the ROM in the scratch folder plays them in room 73 instead of the castle's own (RoomMusicLUT entry 0)

def record(place, frames, tmp, sid=0):
    place, _, poke = place.partition("|"); save, keys, rom = tmp + ".srm", tmp + ".keys", G.ROM
    if os.environ.get("R_SAVE"): open(save, "wb").write(open(os.environ["R_SAVE"], "rb").read())
    else: G.blank_save(save)
    open(keys, "w").write(open(os.environ["R_KEYS"]).read() if os.environ.get("R_KEYS") else G.LOAD_KEYS); more = dict(LANDSTALKER_WARP=place, LANDSTALKER_VOL_SFX=0, LANDSTALKER_VOL_MUSIC=100, LANDSTALKER_WAV=tmp)
    if poke: more["LANDSTALKER_POKE"] = poke
    if sid in SCENE: rom = tmp + ".md"; b = bytearray(open(G.ROM, "rb").read()); b[0x2A32 + SCENE[sid]] = sid; open(rom, "wb").write(b)
    try:
        log = G.run(frames, G.env(save, keys, **more), rom); room = place.split(":")[0]
        if ("-> room %s " % room) not in log: raise SystemExit("game_music: the warp to room %s did not happen" % room)
        w = wave.open(tmp); return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).copy()
    finally:
        for q in (tmp, save, keys, tmp + ".md"):
            if os.path.exists(q): os.remove(q)
# length of one round in seconds, measured once in long recordings (2026-12-27): so only start + one round + a little has to be recorded, and $01 (never quite the same twice) comes out too.
# $13 has 74.684 s everywhere in 584 s; the 208.5 s believed since 2026-12-24 were the user's OWN SONG (Mods/music 'Treasure Hunter Nigel', 208.56 s), recorded because his songs were on then.
# A game that plays at another speed (no likeness there): the long way, period()
ROUNDS = {0x1D: 55.509, 3: 39.966, 0x13: 74.684, 0x21: 119.769, 0x23: 71.909, 0x24: 40.947, 0x25: 64.707, 0x16: 109.806, 0x28: 143.948, 0x01: 65.688, 0x02: 47.334,
          0x0A: 197.271, 0x12: 68.975, 0x14: 47.615, 0x15: 40.485, 0x22: 185.435, 0x26: 74.482, 0x27: 203.291, 0x29: 193.949, 0x2A: 69.259, 0x2B: 240.251, 0x1F: 29.139, 0x2F: 82.470, 0x2D: 67.240, 0x0E: 188.730}
START = {0x2A: 24, 0x27: 8, 0x29: 8}      # seconds until the round begins: these have an opening that comes only once (Kazalt about 20 s); the others 4, so that the fade of the room change is over
FROM_START = {0x1F, 0x2F, 0x2D, 0x0E}      # begin in the middle of a scene: with their first note
def need(sid): return int(980 + (START.get(sid, 4) + ROUNDS[sid] + 8) * 60) if sid in ROUNDS and not os.environ.get("R_FRAMES") else int(os.environ.get("R_FRAMES", LONG.get(sid, 16000)))      # R_FRAMES = pictures to record per piece (then the round is looked for)
def known(a, sec, start=4):
    """round of known length -> (likeness, samples): the best shift within 40 ms, on 6 seconds after the start"""
    m = a.astype(np.float64).mean(1); L = 6 * RATE; o = int(start * RATE); w = int(.04 * RATE); c = int(round(sec * RATE)); q = m[o + c - w:o + c + w + L]; r = m[o:o + L]
    if len(q) < L + 2 * w: return 0.0, c
    N = 1 << (len(q) + L).bit_length(); x = np.fft.irfft(np.fft.rfft(q, N) * np.conj(np.fft.rfft(r, N)), N)[:2 * w + 1]; e = np.concatenate([[0], np.cumsum(q ** 2)]); x = x / np.sqrt(np.maximum((e[L:L + 2 * w + 1] - e[:2 * w + 1]) * (r ** 2).sum(), 1)); k = int(x.argmax()); return float(x[k]), c - w + k
def period(a):
    """length of one round in samples: best shift of a stretch from the middle, coarse on the loudness curve, then to the sample"""
    m = a.astype(np.float64).mean(1); n = len(m); ref0 = n // 3; L = 12 * RATE; h = 64; e = m[:n // h * h].reshape(-1, h); c = e.mean(1); r = c[ref0 // h:(ref0 + L) // h]; r = r - r.mean(); N = 1 << (len(c) + len(r)).bit_length()
    x = np.fft.irfft(np.fft.rfft(c, N) * np.conj(np.fft.rfft(r, N)), N)[:len(c) - len(r)]; s2 = np.convolve(c ** 2, np.ones(len(r)), "valid")[:len(x)]; x = x / np.sqrt(np.maximum(s2 * (r ** 2).sum(), 1)); at = ref0 // h; later = np.arange(len(x)) > at + 8 * RATE // h; best = x[later].max(); k = int(np.nonzero(later & (x > best - .02))[0][0]); k = max(range(k, min(k + 400, len(x))), key=lambda i: x[i])
    R = m[ref0:ref0 + 4 * RATE]; score = []; base = k * h - at * h
    for d in range(base - 3 * h, base + 3 * h): q = m[ref0 + d:ref0 + d + 4 * RATE]; score.append((np.dot(R, q) / np.sqrt(np.dot(R, R) * np.dot(q, q)), d))
    return max(score) + (best,)
def main():
    places = {k: v for k, v in {**PLACES, **{q: PLACES[0x25] for q in SCENE}}.items() if not os.environ.get("ONLY") or str(k) in os.environ["ONLY"].split(",")}; places.update({int(a.split("=")[0], 0): a.split("=")[1] for a in sys.argv[1:]}); os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, "music.json"); book = json.load(open(p)) if os.path.exists(p) else {}
    jobs = int(os.environ.get("R_JOBS", 0)) or max(1, (os.cpu_count() or 2) // 2); pool = ThreadPoolExecutor(jobs); print("game_music: %d pieces, %d at once, half a minute each" % (len(places), jobs), flush=True)
    takes = {sid: pool.submit(record, place, need(sid), os.path.join(OUT, "tmp%d.wav" % sid), sid) for sid, place in places.items()}
    for sid, place in places.items():
        a = takes.pop(sid).result(); print("game_music: $%02X recorded in %s" % (sid, place), flush=True); fr = RATE / 60; start = int((920 if sid in ONCE or sid in FROM_START else 980) * fr); a = a[start:]; loud = np.nonzero(np.abs(a).max(1) > 60)[0][0]; a = a[loud:]
        if sid in ONCE:
            on = np.nonzero(np.abs(a).max(1) > 30)[0]; gap = np.nonzero(np.diff(on) > 2 * RATE)[0]; end = on[gap[0] if len(gap) else -1] + RATE // 2      # the first real silence: what comes long after it is not the piece any more
            out = a[:end].astype(np.float64); out[:1300] *= np.linspace(0, 1, 1300)[:, None]; out = (out * min(26000 / max(np.abs(out).max(), 1), 4.0)).astype(np.int16)
            with wave.open(os.path.join(OUT, "%d.wav" % sid), "wb") as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(RATE); o.writeframes(out.tobytes())
            book[str(sid)] = {"file": "%d.wav" % sid, "loop_begin": 0, "loop_end": 0, "once": True, "seconds": round(end / RATE, 2)}; json.dump(book, open(p, "w"), indent=1); print("game_music: -> %d.wav, once, %.1f s" % (sid, end / RATE)); continue
        if sid in ROUNDS and not os.environ.get("R_FRAMES"):
            same, d = known(a, ROUNDS[sid], START.get(sid, 4)); rough = same
            if same >= .5: same = 1.0      # the length is known, the likeness only says that it is the same piece at the same speed
            else: print("game_music: $%02X does not fit the known length, recording it long" % sid, flush=True); a = record(place, LONG.get(sid, 16000), os.path.join(OUT, "tmp%d.wav" % sid), sid)[start:]; a = a[np.nonzero(np.abs(a).max(1) > 60)[0][0]:]; same, d, rough = period(a)
        else: same, d, rough = period(a)
        print("game_music: one round %.3f s, equality %.4f (coarse %.3f)" % (d / RATE, same, rough))
        if same < .8: print("game_music: $%02X NOT written: no round found, the piece is longer than a third of the recording (R_FRAMES=30000)" % sid); continue
        b = int(START.get(sid, 4) * RATE); m = a.astype(float).mean(1)      # the round starts 4 s in (START), so the fade of the room change is over; a short cross fade hides the last difference
        out = a[:b + d].astype(np.float64); n = 1024; f = np.linspace(0, 1, n)[:, None]; out[-n:] = out[-n:] * (1 - f) + a[b - n:b] * f; gain = 26000 / max(np.abs(out).max(), 1); out = (out * min(gain, 4.0)).astype(np.int16)
        with wave.open(os.path.join(OUT, "%d.wav" % sid), "wb") as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(RATE); o.writeframes(out.tobytes())
        book[str(sid)] = {"file": "%d.wav" % sid, "loop_begin": b, "loop_end": b + d, "seconds": round((b + d) / RATE, 2)}; json.dump(book, open(p, "w"), indent=1); print("game_music: -> %s/%d.wav, %.1f s, %.1f MB, louder x %.2f" % (OUT, sid, (b + d) / RATE, len(out) * 4 / 1e6, min(gain, 4.0)))
if __name__ == "__main__": main()
