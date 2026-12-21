# Trailer tools (2026-10-25)

Builds the English 90s-style commercial for Project-Friday from the user's own recordings. Only the recipe is in git:
footage, music, frames and the video stay in `~/.landstalker_trailer/` (ROM-derived, never commit).

1. `cc -O2 -o ~/.landstalker_trailer/crtpipe crtpipe.c -lm`: applies the game's own display filters (`tools/display_core.c`: sharp, Scanlines, CRT, CRT Pro, CRT Curved) to raw frames.
2. `~/.landstalker_trailer/venv/bin/python capture.py sheet <source> [step]`: contact sheet of a recording (find frame ranges).
   `capture.py all` / `capture.py clip <name>`: frames of every clip in `clips.py` (headless replay of `~/Project-Friday-Test/aufnahmen` / `docs/replays` recordings with their save copies,
   isolated HOME so the user's settings never change; `LANDSTALKER_SHOT` frames, Quick Equip via `LANDSTALKER_WINSHOT` + `LANDSTALKER_EQHOLD` / `_EQDIR`).
3. `render.py [--preview] [--from S --to S]`: composes the trailer at 1920x1080 / 60 fps on the bars of the music (`~/.landstalker_trailer/music/song.mp3`,
   bar 1.4275 s from 1.23 s, measured), writes `~/.landstalker_trailer/trailer.mp4`.

Venv: `python3 -m venv ~/.landstalker_trailer/venv && ~/.landstalker_trailer/venv/bin/pip install pillow numpy`.
Pitfalls: `LANDSTALKER_WINSHOT` only reads ~200 characters of its frame list (capture.py runs several identical replays); old recordings desync on the
current build (footage only, check the contact sheets); the opening uses WIDE 0 / TALL 0, the reveal composes the same frames captured twice (0/0 and 39/1).

# Trailer 2.0 (2026-11-17, modern style)
Footage is shot by the lead itself, no user recording needed: `shoot.py` runs the build in a HIDDEN full-HD window (test aid `LANDSTALKER_WINSIZE`, tools/patch_winsize.py;
the light exists only on the GPU) with `LANDSTALKER_PRESENT_SHOT` for every frame, warps Nigel into a room (`LANDSTALKER_WARP`, cell from `proxysurvey.start_cell` or `ROOM:X,Y`)
and drives him with own input lines (`scenes.py`). Each scene becomes `~/.landstalker_trailer/v2/clips/NAME.mp4` (PNGs deleted). `shoot.py survey ROOMS DAYTIME TAG` = one picture per room.
`render2.py` cuts on the bars of the same song (thin captions, amber accent, push-ins, split screens). Pitfalls: the GPU-time guard switches Lighting off when PNG dumping makes frames slow
(shoot.py sets `LANDSTALKER_GL5_MAXMS` / `LANDSTALKER_GPULT_MAXMS` = 1000 and prints LIGHT OFF! if it still happens); a warp into the room the base save stands in (700) can leave the
room black (warp from the room centre); `LANDSTALKER_DAYTIME` starts the clock when the base enters its first outdoor room (frame ~240), not at the warp; `R` = +X, `D` = +Y.

# Trailer 3 (2026-12-06, ALL additions over the original, song 'Treasure Hunter Nigel')
Same tools, own folder: `export TRAILER_OUT=~/.landstalker_trailer/v3`, scenes `t3_*` in `scenes.py`, cut in `render3.py` (imports render2's helpers).
Music: the user's song in `v3/music/song.mp3` (160 BPM, bar 1.49936 s from 0.0116 s); the song repeats its form after 46 bars, so bars 0..23 + 70..138 give a clean
138 s edit (`v3/music/edit_138s.mp3`: ffmpeg atrim 0..36.06 + 104.97..end, 50 ms acrossfade). `shoot.py survey ROOMS DAYTIME TAG` picks rooms (warping into the ship
495 starts its cutscene and blocks the next warps: take ship footage from a user replay). New: several warps per scene (`warp` 'a;b;c' + `LANDSTALKER_WARP_AT` in env),
`"win": True` = the WINDOW picture (`LANDSTALKER_WINSHOT=a-b`, tools/patch_display.py) for scenes whose point is an on-screen overlay (Save State picker, Quick Equip strip:
they are not in LANDSTALKER_PRESENT_SHOT), the Save State picker driven by `LANDSTALKER_SPSIM`, Mod Workshop stills by `LANDSTALKER_WSSHOT` (+ `_TAB`, `_LANG en_tone`:
the workshop lists translations only). NEVER use the workshop's Music page in public footage: it prints the mods folder path (= the user's home folder).
Replays that desync on the current build (castle 1209 at 960, beach 1210 at 720) can still be fine as pictures: look at the clip; rec_20261120_0537 (bath) went elsewhere,
rec_20261121_2208 room 101 at 9000..9720 is exact.
Second cut (2026-12-07, user: 'too many repeats, Nigel walks into walls / people'): every room once, most shots from the user's own play.
`harvest.py` lists one stretch per room where Nigel moves at every checkpoint of a recording (checkpoint X / Y are HEX 'cell.sub', e.g. '14.EE');
`scenes.py HARVEST` = the chosen parts, `shoot.py harvest [REC..]` = ONE replay per recording, 4 x fast forward between the parts (test aid
`LANDSTALKER_FFWD_RANGES=a-b,..`, tools/patch_ffwd.py) WITH `LANDSTALKER_SNDCLOCK=0` (without it the fast parts desync the replay: the game reads the sound side),
clips `h_<room>.mp4`; `hcheck.py` = room right? + frames of pushing (direction held, no movement) + the best 3 s window per part -> v3/hcheck.txt, render3.py starts
each h_ clip there (HOFF). Recordings before 2026-11-21 desync on the current build (11-19 / 11-20); rec_20261204_0722 hangs at frame ~296 in the hidden window.
`render3.py --jobs N` renders N parts in parallel and joins them without re-encoding.
Cuts F / G (2026-12-07, user accepted G): `wipe` takes `rev=True` (original first, the divider uncovers 2.0) and `hold`; `ws` = the Mod Workshop demo (stills `t3_ws_music`
with the Folder line painted over in the cut, `t3_ws_type0..3` = typing 'Hero' with LANDSTALKER_WSSHOT_EDIT=1, nothing saved); `lang_list` = all languages, CJK font only for Hangul / kanji;
triple splits centre each clip in its panel. `shoot.py survey ROOMS HOUR TAG` with TAG ending `_off` = light off; `SURVEY_BASE=late|now` (the 'now' base has Lighting off).


# Room editor showcase (2026-12-12, user: 'Early Feature Showcase des Raumeditors', music 'Bustling Street' from the user's Mods/music)
Recipe in `editor_showcase/`, output in `~/.landstalker_trailer/editor/` (never in git): `showcase.mp4` (95 s, 1920x1080 60 fps) + `thumbnail_room_editor.jpg`.
1. Editor footage: an isolated editor copy (`ed.sh`: own HOME / Mods, modws.dat P line patched, `lang/ws_*.dat` fonts, `--frames 1200`) runs the
   `storyboard.py` steps (LANDSTALKER_RESCRIPT) at `LANDSTALKER_RESIZE=1920x1080` with the test aid `LANDSTALKER_REVIDEO=<fifo>`: one raw RGB frame per
   step / per `w<n>` frame, written only after the composer is idle (no half-built pictures); ffmpeg reads the fifo -> `editor_raw.mp4` (30 fps).
   No rooms in Mods/rooms = the editor starts with an empty 'New room 1024'. Logical points = picture / 3; cursor moves need a no-input step between
   two presses (`k0`: the editor debounces held directions in real time); the figure cards scroll when a card near the right edge is chosen (pick
   left to right, the rightmost last); the exit window closes with `B` (a click beside it outside the canvas does not); stairs need a terrace exactly
   4 heights up (the height selector counts from the ground: 4).
2. Game clips: `gshot.sh NAME GOTO INPUT FIRST LAST` = hidden full-HD GPU window, ORTEST on rec_20261209_2017 into `game_room.json` (the editor's room
   + English texts, girl / chicken walking, dog standing), LANDSTALKER_GOTO + input lines, PRESENT_SHOT for every frame -> NAME.mp4.
3. `render_ed.py [--preview]`: title over the blurred finished room, editor at 86 % on a dark band with captions at the storyboard marks, 'ONE BUTTON:
   PLAY YOUR ROOM' card, gA (talk) + gB (jump on the dog), end card; music fades out over the last 4 s. `thumb.py` = the YouTube thumbnail (BUILD | PLAY!).

# Massan 3D showcase (2026-12-21, user: short, only 'Original' / '3D Testing' captions, music 'Bustling Street')
Output in `~/.landstalker_trailer/remake/` (never in git): `massan_3d.mp4` (37 s, 1920x1080 60 fps) + `thumbnail_massan_3d.jpg` (1992 | 3D, MASSAN 3D TESTING).
1. `remake/tools/rom_picture.py ROM 592 600 -16 1056 912 DIR` -> `orig.png` (the whole room picture); `LANDSTALKER_GODOT_COMPARE="600,-16,1056,912,2,ortho.png,figures"
   godot --path remake/godot res://compare.tscn` -> the remake in the SAME projection with the people (dissolve at the same spot).
2. `LANDSTALKER_GODOT_FRAMES=.../frames godot --path remake/godot res://movie.tscn --disable-vsync --write-movie godot_raw.avi --fixed-fps 60`:
   `remake/godot/movie.gd` = director (Nigel's stick / buttons per pass) + camera wishes per phase (orbit, swoop, walk, talk, slash, finale);
   HD frames come from a 1920x1080 SubViewport (the Deck screen clamps the window, so the Movie Maker picture is only 1280x800), the AVI gives the
   effects' sound in step. Without `--disable-vsync` a hidden window renders ~0.1 fps; with it ~4 fps (1868 frames in ~7 min).
3. `remake/tools/massan_video.py` (cut, music from `landstalker/Mods/music`, alimiter with level=0: the default level re-normalises to 0 dB);
   `--thumb` = the thumbnail from `thumb_3d.png` (a footage frame) and the original picture.
