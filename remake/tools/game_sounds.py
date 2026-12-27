#!/usr/bin/env python3
"""game_sounds.py [--voices | --menu] [ROM]  -- records original sound effects for the Godot front end from the user's own build + ROM
(local only, never in git): ~/.landstalker_remake/assets/sounds/<name>.wav.

How: the recompiled game runs headless with the music muted (LANDSTALKER_VOL_MUSIC=0), the test aid
LANDSTALKER_SNDCMD_TEST sends each sound command at a fixed frame, LANDSTALKER_WAV captures the output (44100 Hz,
16 bit stereo); every effect is cut from its frame until the sound has died away (trailing silence trimmed).
Sound ids: $59 SND_Rumble (stone gate, PostUseIdolStone $008C8E), $42 / $43 the menu cursor (move, select; save slots and pause box), $68 SND_MenuOpen (START opens the menu, CheckForMenuOpen $007624; closing it is silent), $53 jump (HandleJump_JumpSoundId $003FCC), $51 sword swing (GameStartSwordSlashStep $00FFE2), $5E landing after a jump
(CheckForLadderClimb_LandSoundId $0021A2), $48 speech blip of the Massan bears (SpriteIdToTalkSfx $0290CA: sprite 2 and 71 -> $48, dog 14 -> $46, hen 15 -> $45). $5D SND_JumpLand (CheckPickUpEntity $006CB0, lifting), $56 SND_Throw, $63 SND_NigelDropObj1 (both ProcessActionButton), $6E SND_Thud (EB_SpecialAnimation $018D8C, a thrown vase bursts). Needs landstalker/build/landstalker (./build.sh)."""
import os, sys, wave
import numpy as np
import player_game as G

SOUNDS = {"sword": 0x51, "land": 0x5E, "talk": 0x48, "talk_dog": 0x46, "talk_hen": 0x45, "jump": 0x53,
          "foe_hit": 0x67, "foe_die": 0x66, "die": 0x65, "hurt": 0x61, "door": 0x55, "gold": 0x6A, "heal": 0x5A, "throw": 0x56, "drop": 0x63, "smash": 0x6E, "lift": 0x5D,
          "move": 0x42, "select": 0x43, "gate": 0x58, "switch": 0x6C, "secret": 0x74, "bump": 0x49, "fall": 0x54, "magic": 0x76, "clang": 0x52, "poison": 0x7A,
          "warp": 0x4D, "mir_warp": 0x79, "skeleton_talk": 0x41}      # tower of Mir and the finale (areas/mir.gd); numbers found again 2026-12-27 by comparing the old recordings with every effect   # $58 SND_DoorLock (iron gates, PostUseKey $008CB6), $6C SND_Switch, $74 SND_PermanentSwitch, $54 SND_Fall (shrines, behaviour programs)   # $5A SND_HealthRecover2 (ItemUseEkeEke)   # $6A SND_PickupMoney (money bag taken)
# the voices: the sound under the letters while somebody speaks, by the figure (SpriteIdToTalkSfx $0290CA) or for the special ones by their number (SpecialCharacterSfxList $02913E); which figure has which: godot/voices.gd.
# --voices records only these
VOICES = {"voice_%02x" % v: v for v in (0x41, 0x45, 0x46, 0x47, 0x48, 0x49, 0x4A, 0x51, 0x55, 0x57, 0x58, 0x5B, 0x69, 0x6A, 0x6B, 0x72)}
JINGLES = {"found": 0x05, "rest": 0x06, "rumble": 0x59}
ENDS = {"rest": 3.13}   # seconds, where the title music follows without a pause   # short pieces of music, recorded with the music on: $05 SND_MusicChestOpen (CheckOpenChest $007052), $06 SND_MusicInnRest (HandleInnStay $025044)

def effects(rom, out, tmp, sounds, first, gap):
    cmds = ",".join(f"{first + i * gap}:{v:X}" for i, v in enumerate(sounds.values()))
    frames = first + gap * len(sounds) + 20
    env = G.env(tmp + ".srm", "", LANDSTALKER_WAV=tmp, LANDSTALKER_VOL_MUSIC=0, LANDSTALKER_SNDCMD_TEST=cmds)
    print(f"game_sounds: running the game headless for {frames} frames ({cmds}) ...")
    G.run(frames, env, rom)
    w = wave.open(tmp)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2)
    per_frame = 44100 / 60
    for i, (name, sid) in enumerate(sounds.items()):
        s = a[int((first + i * gap) * per_frame):int((first + (i + 1) * gap - 5) * per_frame)]
        loud = np.nonzero(np.abs(s).max(axis=1) > 8)[0]
        if len(loud) == 0:
            print(f"game_sounds: {name} (${sid:02X}) is silent, skipped")
            continue
        s = s[loud[0]:loud[-1] + 1]
        path = os.path.join(out, name + ".wav")
        with wave.open(path, "wb") as o:
            o.setnchannels(2); o.setsampwidth(2); o.setframerate(44100); o.writeframes(s.tobytes())
        print(f"game_sounds: {name} (${sid:02X}) {len(s) / 44100:.2f} s, peak {int(np.abs(s).max())} -> {path}")

def menu_open(rom, out):      # $68 SND_MenuOpen: START pressed in the running game.  As a command at the title (effects) the same number dies away, in a room it is held for a second, so it is taken where the player hears it
    base = os.path.join(out, "capture_menu"); save, keys, tmp = base + ".srm", base + ".txt", base + ".wav"
    try:
        G.blank_save(save)
        open(keys, "w").write(G.LOAD_KEYS + "900 0080\n906 0000\n")
        print("game_sounds: running the game headless for 1100 frames (START opens the menu) ...")
        G.run(1100, G.env(save, keys, LANDSTALKER_WAV=tmp, LANDSTALKER_VOL_MUSIC=0), rom)
        w = wave.open(tmp); s = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2)[898 * 735:]
        loud = np.nonzero(np.abs(s).max(axis=1) > 8)[0]
        if len(loud) == 0: print("game_sounds: menu_open ($68) is silent, skipped"); return
        s = s[loud[0]:loud[-1] + 1]; path = os.path.join(out, "menu_open.wav")
        with wave.open(path, "wb") as o:
            o.setnchannels(2); o.setsampwidth(2); o.setframerate(44100); o.writeframes(s.tobytes())
        print(f"game_sounds: menu_open ($68) {len(s) / 44100:.2f} s, peak {int(np.abs(s).max())} -> {path}")
    finally:
        for f in (save, keys, tmp):
            if os.path.exists(f): os.remove(f)

def main():
    if "--menu" in sys.argv:      # only the sound of the menu
        rom = next((a for a in sys.argv[1:] if a[:2] != "--"), G.ROM); out = os.path.join(G.ASSETS, "sounds"); os.makedirs(out, exist_ok=True); menu_open(rom, out); return
    only = "--voices" in sys.argv; rom = next((a for a in sys.argv[1:] if a[:2] != "--"), G.ROM)
    out = os.path.join((os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")), "sounds")
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, "capture_tmp.wav")
    first, gap = 300, 100
    for group in (VOICES,) if only else (SOUNDS, VOICES):
        for part in range(0, len(group), 12):      # in groups: what comes later than about 25 s stays silent
            effects(rom, out, tmp, dict(list(group.items())[part:part + 12]), first, gap)
    if only: os.remove(tmp); return
    per_frame = 44100 / 60
    os.remove(tmp)
    menu_open(rom, out)
    for name, sid in JINGLES.items():
        env = G.env(tmp + ".srm", "", LANDSTALKER_WAV=tmp, LANDSTALKER_SNDCMD_TEST=f"{first}:{sid:X}")
        if name == "rumble":            # an effect, but silent at the end of the long list above: alone, music off
            env["LANDSTALKER_VOL_MUSIC"] = "0"
        G.run(first + 420, env, rom)
        w = wave.open(tmp)
        s = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2)[int((first + 1) * per_frame):]
        loud = np.nonzero(np.abs(s).max(axis=1) > 40)[0]
        s = s[loud[0]:]
        quiet = [i for i in range(0, len(s) - 22050, 441) if np.abs(s[i:i + 22050]).max() <= 40]      # half a second of silence = the piece is over (then the title music comes back)
        s = s[:quiet[0] if quiet else len(s)]
        if name in ENDS:
            s = s[:int(ENDS[name] * 44100)].copy()
            s[-2646:] = (s[-2646:] * np.linspace(1, 0, 2646)[:, None]).astype(np.int16)
        path = os.path.join(out, name + ".wav")
        with wave.open(path, "wb") as o:
            o.setnchannels(2); o.setsampwidth(2); o.setframerate(44100); o.writeframes(s.tobytes())
        env10 = [int(np.abs(s[i:i + 4410]).max()) for i in range(0, len(s), 4410)]
        print(f"game_sounds: {name} (${sid:02X}) {len(s) / 44100:.2f} s, loudness per 0.1 s {env10} -> {path}")
        os.remove(tmp)

if __name__ == "__main__":
    main()
