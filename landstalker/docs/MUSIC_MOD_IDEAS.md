# Replace the music by mods: PROTOTYPE BUILT 2026-12-02 (MP3; see 'Status' at the end)

Date 2026-12-01, dev bba3763. User: "ob wir via Mod Musik ersetzen können ... müsste die Musik gleich lang sein oder dürfte die auch anders lang sein, und könnte das auch
MP3-Format sein oder muss es OGG sein?" Read in our code, the notes and the reference disassembly only; nothing was built or listened to.

## Short answer
- **Yes, it looks feasible.** Files in the player's own Mods folder, per music number; no file = the original music.
- **Length:** music that loops (rooms, towns, dungeons, bosses) may have any length. Short pieces (item found, gold, ...) have a fixed time slot, see below. Music that
  goes with a scene (intro, ending, cutscenes) may have another length too, but then it no longer fits the pictures.
- **Formats:** OGG Vorbis recommended (exact loops, small files). MP3 is possible too. Neither is a must.

## How it could work
1. The 68K sends a music number to the sound driver (mailbox Z80 `$1FFF`, FORMATS 'Sound driver'). Take the number there (verify which numbers are music / effects / fades).
   Only numbers with a mod file start our own player; the reference has 40 music files + `music_null`, which of them are short pieces must be listed.
2. **The original driver keeps running**, only its music is silent for that piece (tools/patch_sndsep.py already scales music and effects per channel: music gain 0). The game's timing, its memory
   and the sound effects stay as they are. Without a mod file nothing changes (proof: LANDSTALKER_WAV sample identical).
3. The decoded file (converted to the game's output rate, stereo) is mixed with the rest just before `platform_queue_audio`, with our Music volume. Decode on a thread of its own with a buffer, so
   a slow disk causes no stutter.

## Choosing the songs
In the Mod Workshop inside the game: **plan in `MOD_WORKSHOP_PLAN.md`** (page 'Music', files, safety). This file is only about playing the songs. Songs lie in `Mods/music/` with any names; `Mods/music/music.json`
says piece -> file, volume, loop. Missing or broken file = the original plays.

## Why short pieces are different (the important find)
`RestoreBGM $000852` waits with WaitUntilZ80Ready `$000820` until Z80 RAM `$A01303` is not 0 (= +3 of the first music channel's block, FM 1: 0 = still playing), then it starts the room music (g_BGM) again. So
**the original piece decides how long the game waits**, even if its sound is muted:
- file shorter than the original: silence for the rest,
- file longer: the room music would cut it off; decide between cutting, a short fade-out and playing on before the room music.
Never make the game wait longer: that changes its timing (replays, speed runs). First version: replace looping music only, keep the short pieces original.
Not every place that plays a short piece was checked.

## Loops
- Plain file = repeat from the start. With an intro: a loop start (and end) in samples: the common OGG tags `LOOPSTART` / `LOOPLENGTH`, or a small text / json file beside the music (also for MP3).
- MP3 encoders add silence at the start and end. It can be removed when the file holds that information (LAME); otherwise a small gap is heard at every repeat. So OGG for loops.

## Decoders (already in the vendored Genesis Plus GX source, NOT compiled into our game today)
- MP3: minimp3 (CC0). OGG: Tremor (BSD-style, its COPYING goes into the licences). Check their quality and speed first; stb_vorbis (public domain / MIT) is another
  possible OGG decoder, not checked. Files come from mods, so decode them defensively (limits, errors = original music, sanitizer run).

## Must be decided / checked before building
- Fade-out, fade-in and stop commands of the driver must also act on our file; the same number again must not restart it, as in the original (`g_SoundCurrentCommand`).
- DAC drums (the notes only guess how they are counted: music unless a type 2 effect plays): check that no effect goes silent and no drum stays audible with the music muted.
- Quick save / load: the file's position is not in the save state. Either store it (new state version) or start the piece again after loading.
- Fast forward, focus pause, the seamless door duck, room changes with the same music (it must play on).
- Memory and CPU on the Deck: stream, do not decode whole files into memory. Different loudness of the files: optional value per piece.
- Place: `Mods/music/` in the Project-Friday folder (rule: own folder only), any file names, assigned in the Mod Workshop (MOD_WORKSHOP_PLAN.md). Optional switch in Options > Audio.

## Rights
We ship no music. Players add their own files. New versions of the original melodies can still be protected, also when they are self-made, so never put them
(including the user's `Musik/massan_orchester*.ogg`) into the repository or a release. They are good local test files if the user agrees.

## Suggested steps
1. Measure: list music numbers with the pieces' names, loops or short pieces, fades (LANDSTALKER_SNDTRACE, reference disassembly).
2. Prototype, off by default: ONE looping piece (Massan) as OGG, then test loop, volume, effects, pause and room changes; without a file: sound identical.
3. All looping music, loop points, MP3. 4. The page 'Music' (MOD_WORKSHOP_PLAN.md, step 4). 5. Short pieces and scene music.

## Status (2026-12-02, user: "könntest du Musik austauschen ja auch machen und selbst testen")
- BUILT: tools/patch_musicmod.py (LK_MUSICMOD v1) + player tools/musicmod/musicmod.c + data tools/musicmod.py (<mods>/music/music.json -> build/lang/musicmod.dat, run by modlayer sync at every start).
  `music.json`: `{"pieces": {"33": {"file": "kirche.mp3", "volume": 100, "loop_start": 0, "loop_end": 0}}}` (key = music number, decimal or "0x21"; loop in seconds, 0 = whole file).
- How: every 68K write to the mailbox $1FFF (mem68k.c) goes to lk_musmod_cmd: 1..$2F with a song = start it (same number while paused = resume), a number without a song = pause (the original plays: fanfares,
  RestoreBGM brings the room music back = resume), $FD fade over 2 s, $FE stop; quick load (z80_set_context) stops it. While it plays, sound.c lk_snd_gain gives the MUSIC channels 0 (effects unchanged).
  Mixed into every block at the start of platform_queue_audio (before the WAV capture), linear resampling to 44100 Hz, mono -> both sides, piece volume x the Music volume.
- Decoder: minimp3 (CC0) is already compiled into the game by Genesis Plus GX (cart_hw/yx5200.c) -> MP3 only for now. OGG (Tremor in the same tree) needs its files in the build lists (zigbuild + CMake).
- TESTS (headless Massan replay, 3000 frames, LANDSTALKER_WAV, own test tone 48 kHz mono, all 47 numbers mapped): commands seen $01, $10 (title), $FE, $21 (church); from the church on only the test tone
  (FFT peaks on its notes), it loops past the 6 s file end; with volume 0 the WAV is SILENT except the effects (original music muted, RMS 1700 -> 0). WITHOUT musicmod.dat the WAV is BYTE IDENTICAL to a build without the patch (3000 frames, built twice for this). Recording rec_20261202_0521 to frame 14000 (all numbers mapped): church $21 -> fade -> town $01 -> fade -> overworld $13 -> tree warp $1D -> $13, each piece starts its song; only $13 mapped: the song plays, $FD fades it, $1D during the fade ends it (fix: a fading song is over, as the original), $13 starts it again. A chest / fanfare pause + resume was not in a recording (the pause path ran with $1D before the fix).
- OPEN: OGG, LOOPSTART tags, the Music page of the workshop (step 4 of MOD_WORKSHOP_PLAN), a test with a short piece (chest / fanfare pause + resume), map / fast forward,
  the user's ears (crackle, loudness). Never ship music; the user's own files stay local.
- 2026-12-02, the user's own orchestra version of the town music (local only, MP3 copy in landstalker/Mods/music, git-ignored; user agreed) on piece 1 ($01 Town = Massan): it plays in the
  recording rec_20261202_0521 (about 42 s in the town), RMS about 6500 against 1600 of the original music (peaks up to 29600, close to clipping with effects on top) -> volume 30 set in
  music.json. Idea: measure each song's loudness once and match it to the original automatically (a 'volume auto' default).
- LK_MUSICMOD v2 (2026-12-02, user: "die Lautstärke pro Song regelbar ... auch direkt in der Modwerkstatt"): LOUDNESS MATCHING: each song is decoded once in a thread, its RMS cached in
  build/lang/musicmod.loud (size, date, path); gain = 1700 / RMS (clamped x0.05..x4) x the song's volume % (100 = as loud as the original music) x the Music volume. The user's file: RMS 5751 -> x0.30
  (= the 30 % chosen by hand before); in the recording RMS 1760..2190 against 1550..1720 of the original. Without songs the WAV stays byte identical.
- WORKSHOP MUSIC PAGE (tools/modws/modws.c lk_ws_page_music): the 40 named pieces (reference names, kind loop / short / scene; the piece the game plays now in gold), A / double click = next song
  file of <mods>/music (.mp3, after the last: Original), Y = Original, left / right = volume -/+10 (0..200 %), saved at once to music.json and APPLIED AT ONCE (the piece playing now switches;
  lk_musmod_set / lk_musmod_save). Short pieces stay original (the game waits for their end). Window test: double click on 'Church' while the game was in the church -> the song started at once,
  music.json written. Open: listening preview, OGG.
- LK_MUSICMOD v3 (2026-12-02, user: "ogg auch ja"): OGG VORBIS through Tremor (Genesis Plus GX core/sound/tremor, BSD-style; its 15 files are added to genrecomp's CMakeLists.txt by
  patch_musicmod.py, tools/zigbuild.py compiles what that list holds; licences Tremor-OGG-decoder-LICENSE-BSD.txt + minimp3-LICENSE-CC0.txt in both packages). One decoder layer
  (lk_mm_src_*: open / read / seek / close) for MP3 and OGG; an OGG's LOOPSTART / LOOPLENGTH comments (samples) give the loop when music.json has none. TESTS: the user's OGG plays unchanged
  (same loudness 5751 as the MP3 copy), a test OGG with LOOPSTART=88200 LOOPLENGTH=44100 played notes 0..7 once, then only 0..3 again and again (the 2..3 s part), without songs the WAV
  stays byte identical. The user's setup now uses the OGG itself (the MP3 copy was deleted). The gcc / cmake build with Tremor was NOT built (zig only).

## Which pieces the game really plays (2026-12-04, static check of the reference disassembly + ROM tables, HANDOFF 0a615)
Sources of a music number: (1) `trap #0` + `dc.w SND_...` in code / cutscene / shop scripts (en), (2) the room music `RoomMusicLUT $002A32` (room header byte 7 & $1F; Evil village -> Happy village by flag, Overworld 1 -> 2 by flag), (3) `g_BGM` writes, (4) figure behaviour scripts: command `$62` = `EB_PlaySound $0190C8` (param = sound number; scripts `SpriteBehaviourTable $09B458`, script i starts at the sum of the byte lengths `SpriteBehaviourOffsets $09B058` [0..i-1]; behaviour id of a room figure = byte 7 | (byte 4 & 3) << 8 of its 8-byte record).
- NEVER played in the game (only the developers' debug sound menu): Fanfare 1 `$04`, Poisoned `$09` (the poison sound in play is the EFFECT `SND_Poison $7A`, gamefuncs).
- Only through figure scripts: Boss `$2F` (rooms 111 Nole arena, 348 lake shrine, 410 / 417 labyrinth, 492), Kayla `$16` also (53 throne room, 142 intro, 567), Duke fanfare `$0B` = ONE figure script in room 111 (Nole arena, next to the boss music start; byte alignment inside the script not parsed, so 'very likely').
- Every other piece of the workshop list has a code / room-table caller. To prove $04 / $09 dead at run time: a sound-trace watch over a full playthrough (not done).

## Sound effect lengths (2026-12-04, measured, HANDOFF 0a616)
Measured headless: LANDSTALKER_ORIGPV_TEST=600:N (the driver plays sound N at frame 600), LANDSTALKER_WAV, end = the last 10 ms block above 1 % of the peak (effects with LANDSTALKER_VOL_MUSIC=0). The same table drives the workshop's Sound effects page (tools/modws/modws.c lk_ws_sfx). "pauses" = the room music stops for it and RestoreBGM waits for the ORIGINAL's end (an own sound should be exactly that long); "goes on" = an effect over the music (an own sound about that long, so it still fits the animation). Dog whistle $0D repeats (~7.5 s period) until the game stops it.

| No. | Name | Length | Music |
|---|---|---|---|
| $05 | Chest opened | 1.96 s | pauses |
| $06 | Inn rest | 5.27 s | pauses |
| $07 | Game saved | 2.21 s | pauses |
| $08 | Healed | 3.89 s | pauses |
| $0C | Fanfare 2 | 6.31 s | pauses |
| $0B | Duke fanfare | 15.24 s | pauses |
| $0D | Dog whistle | repeats | pauses (NOT moddable: left out 2026-12-04, the looping music of the one dog scene) |
| $0F | Friday appears | 1.24 s | pauses |
| $53 | Jump | 0.34 s | goes on |
| $5D | Climbing / pick up (disassembly: JumpLand; every 4th frame on a vine / ladder) | 0.10 s | goes on |
| $54 | Fall | 0.62 s | goes on |
| $5E | Landing (after a jump or fall; disassembly: LadderClimb) | 0.19 s | goes on |
| $51 | Sword swing | 0.12 s | goes on |
| $52 | Sword hit | 0.24 s | goes on |
| $77 | Slash 1 | 0.25 s | goes on |
| $78 | Slash 2 | 0.35 s | goes on |
| $56 | Throw | 0.12 s | goes on |
| $5F | Throw 2 | 0.14 s | goes on |
| $63 | Put down | 0.23 s | goes on |
| $62 | Passage appears (disassembly: NigelDropObj2; LoadTileSwap) | 0.21 s | goes on |
| $60 | Rebound (NEVER played by the game: checked on the ROM 2026-12-04; not on the workshop page) | 0.09 s | goes on |
| $6E | Thud | 0.27 s | goes on |
| $61 | Nigel hurt 1 (the in-game hurt sound: ProcessPlayerDamage $0164D2) | 0.23 s | goes on |
| $64 | Nigel hurt 2 | 0.28 s | goes on |
| $65 | Nigel dies | 1.07 s | goes on |
| $67 | Enemy hit 1 | 0.74 s | goes on |
| $70 | Enemy hit 2 (NEVER played by the game: checked on the ROM 2026-12-04; not on the workshop page) | 1.47 s | goes on |
| $66 | Enemy dies 1 | 0.50 s | goes on |
| $6F | Enemy dies 2 (NEVER played by the game: checked on the ROM 2026-12-04; not on the workshop page) | 0.70 s | goes on |
| $57 | Enemy noise | 0.29 s | goes on |
| $71 | Fireball 1 | 1.08 s | goes on |
| $72 | Voice (special character) (SpecialCharacterSfxList; disassembly: Fireball2) | 1.43 s | goes on |
| $6D | Explosion (NEVER played by the game: checked on the ROM 2026-12-04; not on the workshop page) | 1.52 s | goes on |
| $5C | Ghost drains life | 0.40 s | goes on |
| $7A | Poison | 1.61 s | goes on |
| $69 | Healing / Friday's voice (her speech blip too) | 0.70 s | goes on |
| $5A | Life restored 2 | 0.91 s | goes on |
| $6A | Gold picked up | 0.79 s | goes on |
| $55 | Door | 0.51 s | goes on |
| $58 | Door locked | 0.18 s | goes on |
| $75 | Latch (NEVER played by the game: checked on the ROM 2026-12-04; not on the workshop page) | 0.31 s | goes on |
| $6C | Switch | 0.61 s | goes on |
| $74 | Switch (stays) | 0.71 s | goes on |
| $59 | Rumble | 2.01 s | goes on |
| $73 | Short rumble (NEVER played by the game: checked on the ROM 2026-12-04; not on the workshop page) | 0.16 s | goes on |
| $4D | Warp pad | 1.41 s | goes on |
| $6B | Kazalt warp | 0.53 s | goes on |
| $79 | Mir warp | 1.10 s | goes on |
| $76 | Friday magic | 0.95 s | goes on |
| $5B | Dog transformation | 0.39 s | goes on |
| $68 | Menu opens | 0.84 s | goes on |
| $42 | Cursor moves | 0.30 s | goes on |
| $43 | Cursor confirms | 0.55 s | goes on |
| $44 | Error buzz | 0.56 s | goes on |
| $41 | Skeleton talks | 0.28 s | goes on |
| $4C | Speech blip 1 (NEVER played by the game: checked on the ROM 2026-12-04; not on the workshop page) | 0.13 s | goes on |
| $4B | Speech blip 2 | 0.13 s | goes on |
| $4A | Speech blip 3 | 0.13 s | goes on |
| $49 | Speech blip 4 | 0.13 s | goes on |
| $48 | Speech blip 5 | 0.13 s | goes on |
| $47 | Speech blip 6 | 0.12 s | goes on |
| $46 | Speech blip 7 | 0.12 s | goes on |
| $45 | Speech blip 8 | 0.13 s | goes on |
| $4E | Drum (NEVER played by the game: checked on the ROM 2026-12-04; not on the workshop page) | 1.02 s | goes on |
| $4F | Cymbal (NEVER played by the game: checked on the ROM 2026-12-04; not on the workshop page) | 0.56 s | goes on |
| $50 | Snare drum (NEVER played by the game: checked on the ROM 2026-12-04; not on the workshop page) | 0.50 s | goes on |

### Which effects the game really plays (2026-12-04, checked on the ROM, HANDOFF 0a620)
A sound number reaches the driver only through `trap #0` (Trap00Handler): (a) an inline word after the trap (whole ROM scanned for 4E40 + word: every hit counted), (b) the word $FFFF = the number in d0; the ROM has 11 such sites: 6 music (RestoreBGM $00085E, LoadRoomMusic, items3 dog whistle end, dialogueactions RestoreBGM_0, scriptfuncs6 RestoreBGM_1 ...), 2 debug menu (MusicMenuPlay_SoundTrap $02A58C + one more), EB_PlaySound_SoundTrap $0190CC (behaviour scripts: every script scanned at both byte alignments = a superset), ProcessChar $023132 (g_TalkSoundEffect from SpriteIdToTalkSfx $0290CA (48 sprite / sound pairs: $41 $45..$4A $51 $55 $5B $6A) or SpecialCharacterSfxList $02913E (15 bytes: 47 69 51 58 57 45 57 51 6B 48 5B 42 43 72 46)), and constant d0 (gamelogic4 SND_Throw, dialogueactions table). NEVER played: $4C $4E $4F $50 $60 $6D $6F $70 $73 $75.
