#!/usr/bin/env python3
"""game_sounds.py [ROM]  -- records original sound effects for the Godot front end from the user's own build + ROM
(local only, never in git): ~/.landstalker_remake/assets/sounds/<name>.wav.

How: the recompiled game runs headless with the music muted (LANDSTALKER_VOL_MUSIC=0), the test aid
LANDSTALKER_SNDCMD_TEST sends each sound command at a fixed frame, LANDSTALKER_WAV captures the output (44100 Hz,
16 bit stereo); every effect is cut from its frame until the sound has died away (trailing silence trimmed).
Sound ids: $59 SND_Rumble (stone gate, PostUseIdolStone $008C8E), $42 / $43 the menu cursor (move, select; save slots and pause box), $53 jump (HandleJump_JumpSoundId $003FCC), $51 sword swing (GameStartSwordSlashStep $00FFE2), $5E landing after a jump
(CheckForLadderClimb_LandSoundId $0021A2), $48 speech blip of the Massan bears (SpriteIdToTalkSfx $0290CA: sprite 2 and 71 -> $48, dog 14 -> $46, hen 15 -> $45). $5D SND_JumpLand (CheckPickUpEntity $006CB0, lifting), $56 SND_Throw, $63 SND_NigelDropObj1 (both ProcessActionButton), $6E SND_Thud (EB_SpecialAnimation $018D8C, a thrown vase bursts). Needs landstalker/build/landstalker (./build.sh)."""
import os, subprocess, sys, wave
import numpy as np

SOUNDS = {"sword": 0x51, "land": 0x5E, "talk": 0x48, "talk_dog": 0x46, "talk_hen": 0x45, "jump": 0x53,
          "foe_hit": 0x67, "foe_die": 0x66, "hurt": 0x61, "door": 0x55, "gold": 0x6A, "heal": 0x5A, "throw": 0x56, "drop": 0x63, "smash": 0x6E, "lift": 0x5D,
          "move": 0x42, "select": 0x43, "gate": 0x58, "switch": 0x6C, "secret": 0x74, "bump": 0x49, "fall": 0x54, "magic": 0x76}   # $58 SND_DoorLock (iron gates, PostUseKey $008CB6), $6C SND_Switch, $74 SND_PermanentSwitch, $54 SND_Fall (shrines, behaviour programs)   # $5A SND_HealthRecover2 (ItemUseEkeEke)   # $6A SND_PickupMoney (money bag taken)
JINGLES = {"found": 0x05, "rest": 0x06, "rumble": 0x59}
ENDS = {"rest": 3.13}   # seconds, where the title music follows without a pause   # short pieces of music, recorded with the music on: $05 SND_MusicChestOpen (CheckOpenChest $007052), $06 SND_MusicInnRest (HandleInnStay $025044)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "landstalker")

def effects(rom, out, tmp, sounds, first, gap):
    cmds = ",".join(f"{first + i * gap}:{v:X}" for i, v in enumerate(sounds.values()))
    frames = first + gap * len(sounds) + 20
    env = dict(os.environ, LANDSTALKER_WAV=tmp, LANDSTALKER_VOL_MUSIC="0", LANDSTALKER_SNDCMD_TEST=cmds)
    print(f"game_sounds: running the game headless for {frames} frames ({cmds}) ...")
    subprocess.run([os.path.join(ROOT, "build", "landstalker"), "--headless", "--frames", str(frames), rom], env=env,
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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

def main():
    rom = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Documents/NonSteamGames/landstalker/landstalker.md")
    out = os.path.join((os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")), "sounds")
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, "capture_tmp.wav")
    first, gap = 300, 100
    for part in range(0, len(SOUNDS), 12):      # in groups: what comes later than about 25 s stays silent
        effects(rom, out, tmp, dict(list(SOUNDS.items())[part:part + 12]), first, gap)
    per_frame = 44100 / 60
    os.remove(tmp)
    for name, sid in JINGLES.items():
        env = dict(os.environ, LANDSTALKER_WAV=tmp, LANDSTALKER_SNDCMD_TEST=f"{first}:{sid:X}")
        if name == "rumble":            # an effect, but silent at the end of the long list above: alone, music off
            env["LANDSTALKER_VOL_MUSIC"] = "0"
        subprocess.run([os.path.join(ROOT, "build", "landstalker"), "--headless", "--frames", str(first + 420), rom], env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
