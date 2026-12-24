#!/usr/bin/env python3
"""intro_tracks.py -> ~/.landstalker_remake/assets/rooms/intro.json + music/intro.wav (LOCAL, read from the user's running game, never in git): the opening of the original (rooms 139 .. 143) written down frame by frame:
where every figure stands, which way it looks, when each message begins, when the picture fades, and the sound of the whole opening.  godot/intro.gd plays it with our figures in our rooms, so every step and note fits.
Needs a recording that starts a new game (R_KEYS, R_SAVE = the save it was made with); about three minutes."""
import json, os, struct, subprocess, sys, time, glob, wave
import numpy as np
H = os.path.expanduser("~"); ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "landstalker"); ROM = os.environ.get("R_ROM", H + "/Documents/NonSteamGames/landstalker/landstalker.md"); KEYS = os.environ.get("R_KEYS", ROOT + "/docs/replays/new_game_intro_shrine_cave.txt")
SAVE = os.environ.get("R_SAVE", H + "/Project-Friday-Test/aufnahmen/save_20261012_2106.srm"); TMP = os.environ.get("R_TMP", H + "/Project-Friday-Test/lktest/intro/spur"); OUT = H + "/.landstalker_remake/assets/"; A, B = 440, 13300
def frame(b):
    a = np.frombuffer(b[:65536], np.uint8).reshape(-1, 2)[:, ::-1].reshape(-1); w = lambda o: int(a[o]) << 8 | int(a[o + 1]); s = lambda o: (w(o) ^ 0x8000) - 0x8000; L = []
    for i in range(16):
        e = 0x5400 + 0x80 * i
        if w(e) & 0x8000: break
        L.append([int(a[e + 0x3B]), s(e + 0x14) - 192, s(e + 0x16) - 192, s(e + 0x12), int(a[e + 4]) >> 6, w(e + 0x24), w(e + 0x26), int(a[e + 8]), int(a[e + 9]), int(a[e + 0xA])])
    text = bytes(a[0x2600:0x2A00]); vdp = b[65536:]; cram = np.frombuffer(vdp[32:160], np.uint8); return dict(room=w(0x1204), room2=w(0x1206), who=L, friday=[int(a[0x114B]), int(a[0x114D]), w(0x588), w(0x58E)], text=hash(text) & 0xffffffff, ink=sum(1 for c in text if c), light=int(cram.astype(int).sum()), cam=[s(0x1200), s(0x1202)], cap=[int(a[0x1159]), w(0x12EE)])
SCENES = [(139, 640, 1445), (140, 1496, 2975), (141, 3026, 3801), (142, 3854, 11735), (143, 11779, 13012)]      # first and last frame of each room (its picture is dark between them)
SAID = [5119, 5389, 5539, 5786, 6091, 6213, 6322, 6647, 6911, 6994, 7076, 7560, 7828, 7954, 8323, 8417, 8899, 9166, 9305, 9591, 9751, 10007, 10119, 10586, 10844, 10984, 11221, 11443, 12038]      # frames where LoadCutsceneDialogue $012674 runs
LINES = [0xFD, 0xFE, 0xFF, 0x100, 0x101, 0x102, 0x103] + list(range(0x104, 0x10B)) + [0x10B, 0x10C, 0x10D] + list(range(0x10E, 0x119)) + [0x119]      # and which entry of the cutscene table
def pack():
    """roh.json -> intro.json (tracks, texts, captions) and the sound of the opening"""
    import room_talk
    T = {int(k): v for k, v in json.load(open(TMP + "/roh.json")).items()}; rom = open(ROM, "rb").read(); tk = room_talk.Talk(rom); w = tk.w; out = dict(scenes=[], says=[], captions=[])
    for room, a, b in SCENES:
        S = dict(room=room, a=a, b=b, who=[]); full = T[a + (260 if room == 139 else 20)]["who"]
        for i in range(len(full)):
            ty = full[i][0]; run = []; first = None
            for f in range(max(a, 871) if room == 139 else a, b + 1):
                q = T.get(f, {}).get("who", []); e = q[i] if i < len(q) and T[f]["room"] == room else None
                if e is None or abs(e[1]) > 3000 or abs(e[2]) > 3000 or e[1] == -192:
                    if first is not None: S["who"].append(dict(i=i, type=ty, a=first, t=run)); first = None; run = []
                    continue
                if first is None: first = f
                run += [round(e[1], 1), round(e[2], 1), e[3], e[4], e[5], e[6]]
            if first is not None and len(run) > 60: S["who"].append(dict(i=i, type=ty, a=first, t=run))
        S["friday"] = [[f] + T[f]["friday"][:2] for f in range(a, b + 1) if f in T and f - 1 in T and T[f]["friday"][:2] != T[f - 1]["friday"][:2]]; out["scenes"].append(S)
    for f, k in zip(SAID, LINES): out["says"].append([f, tk.cmd(0x2542E, w(0x2542E + 2 * k))["lines"] or ["07E0"]])
    ltr = lambda q: "".join(" " if c == 0 else chr(64 + c) if c < 27 else "123456789"[(c - 27) % 9] if c < 36 else "" for c in q); last = None
    for f in sorted(T):
        c = T[f]["cap"]
        if last is not None and c[1] > last[1]: a = struct.unpack(">I", rom[0xC59E + 4 * (c[0] - 1):0xC5A2 + 4 * (c[0] - 1)])[0] + 10; q = rom[a:rom.index(255, a)]; out["captions"].append([f, c[1], c[0], ltr(q[:16]).strip(), ltr(q[16:]).strip()])
        last = c
    json.dump(out, open(OUT + "rooms/intro.json", "w")); v = wave.open(TMP + "/a.wav"); r = v.getframerate(); v.setpos(int(SCENES[0][1] * r / 60)); n = int((13048 - SCENES[0][1]) * r / 60); s = np.frombuffer(v.readframes(n), np.int16).astype(float); s *= min(4.0, 26000 / max(np.abs(s).max(), 1)); k = int(r * .6) * 2; s[-k:] *= np.linspace(1, 0, k)
    with wave.open(OUT + "music/intro.wav", "wb") as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(r); o.writeframes(s.astype(np.int16).tobytes())
    print("intro_tracks: %d KB, %d lines, captions %s" % (os.path.getsize(OUT + "rooms/intro.json") // 1024, len(out["says"]), [c[2:] for c in out["captions"]]))
def main():
    if "pack" in sys.argv: return pack()
    d = TMP + "/d"; os.makedirs(d, exist_ok=True); [os.remove(f) for f in glob.glob(d + "/*")]; open(TMP + "/s.srm", "wb").write(open(SAVE, "rb").read()); env = dict(os.environ, LANDSTALKER_SAVE=TMP + "/s.srm", GENRECOMP_INPUTSCRIPT=KEYS, LANDSTALKER_WAV=TMP + "/a.wav", GENRECOMP_DUMPRANGE="%d:%d" % (A, B), LANDSTALKER_VOL_MUSIC="100", LANDSTALKER_VOL_SFX="100")
    p = subprocess.Popen([ROOT + "/build/landstalker", "--headless", "--frames", str(B + 5), "--ram-dump", d + ":1", ROM], env=env, stdout=open(TMP + "/log.txt", "w"), stderr=subprocess.STDOUT); T = {}
    while True:
        over = p.poll() is not None; fs = sorted(glob.glob(d + "/*.bin")); fs = fs if over else fs[:-2]
        for f in fs:
            n = int(os.path.basename(f)[4:-4])
            if n >= A: T[n] = frame(open(f, "rb").read())
            os.remove(f)
        if len(T) % 500 < len(fs): print("intro_tracks: frame", max(T, default=0), flush=True)
        if over: break
        time.sleep(.5)
    json.dump(T, open(TMP + "/roh.json", "w")); print("intro_tracks: %d frames, rooms" % len(T), sorted({t["room"] for t in T.values()})); pack()
if __name__ == "__main__": main()
