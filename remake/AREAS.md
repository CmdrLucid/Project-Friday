# Building rooms with several sessions at once (since 2026-12-24)

User, 2026-12-24: build the remaining rooms with two or three Opus agents (since the same evening at medium effort, only the lead at high), **the game mechanics together with the room: keys, switches, flag events, puzzles, bosses**. One agent = one area = one worktree and branch; the lead merges into `dev`.

| area | rooms | branch | enters from |
|---|---|---|---|
| thieves | 184..226 thieves' hideout, 183 raft outside Ryuma | agent/thieves | 610 Ryuma |
| kerker (part `crypt` 646..659 OPEN since 2026-12-24) | 36 37 93 104..110 640 dungeon of Mercator, 34 35 tower, 646..659 crypt | agent/kerker | castle 74 / 76 / 83 / 90, 639, house 667 |
| mir | 750..784 Mir Tower, then 464 465 475 the way there | agent/mir | 458 / 461 / 466 (not built) |

## How a room comes into being
1. `python3 remake/tools/dungeon_room.py N` reads cells, exits, entities with their BEHAVIOUR PROGRAM, story rules, talk, versions by flag from the user's ROM -> `dun<N>.json` (LOCAL).
2. `ROOM=N python3 remake/tools/build_asset.py dungeon_rooms` builds floor and walls (Blender, 10 to 20 s).
3. `godot/areas/<area>.tscn` shows it; `acts.gd` plays the original programs, so gates, switches, balls, platforms, crates and chests work by themselves; what is missing: models (`forms`), enemies (`fighters`), conditions, scenes, special cases.
The files that belong to an area and what goes into them: `lib/areas/__init__.py`. How the shrines and King Nole's cave were done: `recipes/dungeon_rooms.py`, `lib/shrinekit.py`, `cavekit.py`, `nolekit.py`, HANDOFF 0a802, 0a805, 0a806, 0a811; MODELS.md last sections.

## Rules
- **Own files first**: `lib/areas/<area>.py`, `recipes/areas/<area>.py`, `godot/areas/<area>.gd`, new kits `lib/<area>kit.py`, new recipes. Changes in shared files (`acts.gd`, `dungeon.gd`, `dungeon_room.py`, `dungeon_rooms.py`, `route.gd`, `room.gd`): only small additions, never a change of what the finished rooms do; the finished shrines are checked again after the merge.
- **Heavy jobs only through `tools/slot.py`**: `slot.py godot ...`, `slot.py game ...`; `build_asset.py` takes its Blender place by itself. No parallel builds of your own. Godot runs have a `timeout` (at most 120 s) and are INVISIBLE: `--headless` for logic, `gamescope --backend headless -W 1280 -H 800 -- godot ...` for pictures (the user may be playing on this machine).
- **Shared LOCAL folder `~/.landstalker_remake/assets`**: write only files of your own rooms and models. Never run without need what rewrites shared ones (`story_rooms.py` without `--area`, `game_models.py`, the shrine recipes). Never touch saves (`LANDSTALKER_GODOT_SAVES` = a folder of your own), `~/.landstalker_*`, `~/Landstalker.sh`, Mods.
- **Scratch** (scripts, logs, pictures): `~/Project-Friday-Test/lktest/raeume_agenten/<area>/arbeit`; what the user should see: ONE picture `AKTUELL_<area>.png` in `~/Project-Friday-Test/lktest/raeume_agenten/<area>/` (contact sheet original | remake).
- **Look at the original first**: a picture of the room out of the user's game or ROM (`tools/rom_picture.py`, romrender) beside every remake picture, compared by yourself, zoomed: walls, doors, heights, stairs, props, colours. Style C (smooth painted diorama, no pixel textures), same graphic in another palette = build once and swap. Walls the original does not draw (S, E) are ours: calm, they fade before the camera.
- **New models** (enemies, props): near-final, small files, after sprite / manual page; look for an existing one first (`~/.landstalker_remake/assets/game/near`, MODELS.md; many enemies of the manual exist). They wait for the user's OK: NOT into `remake/models/` and not into `game_models.py`; list them in your report. Read `MODELING_LESSONS.md` before modelling.
- **Mechanics as in the original**: look into the disassembly in `~/Project-Friday-Test/landstalker_disasm` (read only) instead of guessing: conditions (`WaitForCondition`), scenes (CSA_xxxx), item use, boss AI, story flags, chest contents, room versions, fall / climb destinations, dark rooms, doors that shut. Flags keep the numbers of the original ("byte.bit").
- **Proof by robot** (`godot/robot.gd`): every exit of every room leads to the right room, every puzzle is solved once with real inputs, every flag event runs from its trigger to its flag, and a key door / switch stays as it is after leaving and coming back. Model: `~/Project-Friday-Test/lktest/schreine/arbeit/alle_tueren.py` (copy it, change the paths to your worktree). Say plainly what was not tested.
- Addresses: from `python3 landstalker/tools/sym.py NAME`, never from the listing of the disassembly (its numbers are a few bytes off).
- Units, ROM rules, names of addresses: `CLAUDE.md`. No ROM data, no generated room files, no game code in git.
- **Git**: commit often on your own branch in your own worktree, do not push, do not touch `dev` / `main` or other worktrees. No changes to HANDOFF / INDEX / LESSONS / symbols.json: write what you learned into `remake/lib/areas/<area>.md` (state per room, facts with addresses and names, open points); the lead carries it over.
- The user's taste, worth reading (`/home/deck/.claude/projects/-home-deck-ProjectL/memory/`): feedback-look-like-original, feedback-check-original-first, feedback-remake-play-notes, feedback-palette-swap, feedback-complete-covered-parts, feedback-measure-first-not-inherit, feedback-sprite-side-by-side, feedback-figure-reference, project-shrines, project-manual-monsters.

## Shared facts since the merge of 2026-12-24 evening
- The things of a room are moved ONCE per pass (dungeon.gd `_update_npcs`, before: twice). Timings of puzzles tested before that are no proof any more: gates, balls, platforms and falling floors now take twice as long, as they should (TEMPO .75).
- `_on_top` (conditions 1 / 30, switches and platforms) also counts enemies, as TA_01 $010FBA does (27 of the swamp shrine: an orc has to hold the switch).
- `training.gd` extends `climb.gd` (ladders and vines everywhere); `PEOPLE` in acts.gd is a `var`, `_command` / `_tile_swap` / `_decay` / `_give` / `_open_sky` / `key_door` are the hooks for an area; `Areas.out_scene`, `Areas.built`, `Areas.variant`.

## Open the area
`OPEN` in `godot/areas.gd` lists the areas the game leads to (2026-12-24 night: thieves, kerker with the crypt, mir). An area is added by the lead after the merge, once its way through works; until then only `LANDSTALKER_GODOT_AREAS=1` goes in.
