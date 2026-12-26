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

## Outdoor areas 2 (since 2026-12-26 noon): the rest of the island under the open sky
User: 'mach selbststaendig mit Aussenraeumen weiter, inklusive Staedten wie Destel aussen, so wie wir es jetzt auch umgesetzt haben, durchgehend soweit moeglich, Story-Flags und Progression beruecksichtigen, Zwischensequenzen wenn es welche gibt
(z. B. Herzog am Weg zum Seeschrein); fuer die Landschaft die HD-Karte zur groben Orientierung; mit 2-3 Agents, HEADLESS im Moment' = **no picture runs of the game (no gamescope, no graphics chip)** until he says otherwise (said so the same day 13:40: picture runs are allowed again, invisible, one at a time through `slot.py godot`; model `lktest/schwert/film.sh`).

| area | rooms (outdoors) | behind doors, if time is left | files of its own |
|---|---|---|---|
| ost | 443 444 441 (Helga's swamp, from 447), 639 (back court, from 638), 460 506 540 521 500 507 520 519 (woods), 556 557 571, 558 559 569 570 573 572, 560 .. 568 (Greenmaze) | 640, 645, 480 479 (Helga), tunnels 574 .. 591 | `rooms/land_ost.json`, `godot/areas/out_ost.gd`, `lib/areas/ost.md` |
| verla | 459 461 (from 458, 465), 463 528 529 530 531, 467 474 543, 468 469 470, 711 (Verla) | 466 462 (caves), houses 713 .. 724, 499 | `rooms/land_verla.json`, `godot/areas/out_verla.gd`, `lib/areas/verla.md` |
| destel | 471 472 473 476 478 481 482, 726 (Destel), 483 488 489 490 525, 501 .. 505 514 508 509 515 541 542 545, 492 487 486 485 484 518, 148 | 517 516, 522 523 526 527, caves 546 .. 555, houses 727 .. 736, 491 | `rooms/land_destel.json`, `godot/areas/out_destel.gd`, `lib/areas/destel.md` |
Tree warps (Tibor's trees 510 511 512 513 533 .. 539) and Kazalt (737 ..) come later (lead).

### How an outdoor room comes into being (as 429 430 442, 638)
1. Look at the original: `remake/tools/rom_picture.py ROM N U V W H DIR` (whole room), the height map (`roomdata.load(ROM, N)`), things and programs (`dungeon_room.things(N)` with PYTHONHASHSEED=0), connections (`landstalker/tools/roomgraph.py`), versions by flag (`$00A3D8`, roomgraph `variants`), names in `landstalker/docs/ROOMS.md`, light shapes that were already measured (`grep N remake/MODELS.md remake/recipes/proxy_*.py`).
2. Seed: `remake/tools/outdoor_room.py N` and `room_cells.py N` (they write into LANDSTALKER_REMAKE_ASSETS/rooms), then `remake/tools/rooms.py freeze N` = the room file in `remake/rooms/` is the truth from now on: correct it by hand (a doorway taken for an exit, ways that lead nowhere, trees taken for rock, houses / stones / flowers from existing models, `houses` with `"opens": 1` for a door leaf).
3. The other side of a border: the neighbour needs the exit back (mostly there already), and no `houses` entry for a room that is outdoors.
4. Place: `remake/tools/world.py positions` (rooms joined by a way find their place by themselves; the first room of a land of its own: `anchors` in your `land_<area>.json`; move it if it lies on something: `world.py map N N ..` draws it), water level / coast / town / gated / which sides are land: your `land_<area>.json` (meaning: head of `remake/tools/landscape.py`).
5. Land: trial build of your rooms only: `LAND_TRIAL=N,N,.. landscape.py trial` (your asset folder, 1 to 3 minutes); NEVER `insel` (the whole island is built by the lead after the merge). Look at the result as pictures you draw yourself with numpy / PIL from trial.bin / .png (heights shaded, paint) beside the ROM picture: no picture runs of the game.
6. Rules of the land (all agreed with the user, all already in landscape.py): what looks walkable is walkable; bushes may need a jump; no rows of stones, no stone on a way; ways are ramps, no dark step; the way between two rooms goes on with what lies at its ends; beaches in bends, sea stays open before them; nothing loose beside a narrow way up; slabs level; no plants in things. The look of the original decides (towns: houses as models, `recipes/town_houses.py` from the measured light shapes), the HD map only gives the rough place (`~/Project-Friday-Test/lktest/schwert/insel.png`).
7. People, story: versions of a room -> `VERSIONS` in `tools/story_rooms.py`, `ACTORS`, `PLAYED`; chapter by flags as `godot/mercator.gd` (`_chapter`, `_all_played`); conditions and scenes from the disassembly (`script/en/cutscenes`, `script/en/characters`, `scripthandling/dialogueactions.asm`, `triggeractions.asm`), lines by number from `landstalker/lang/en_tone.json`. What the original bars until a flag is barred here too, with its own reason (guard, stone, whirlwind). Write down every flag you use and who sets it.
8. Things in the air, platforms, chests, signs: `fixed` of the room file (`godot/outside.gd`: chest, sign, body, switch, board, stone, glide, spikes).
9. Enemies: `FOES` in outdoor_room.py and `route.gd`; all colours of the figures exist in `game/near/monsters/`.
### Proof (headless)
Robot runs (`godot/robot.gd`; model: `~/Project-Friday-Test/lktest/schwert/weg.sh`): every border both ways, every way through every room, every chest and climb with real jumps, every scene from its trigger to its flag, a shut way is shut before its flag; 0 script errors. `LANDSTALKER_GODOT_WALKCHECK=FILE` (as `lktest/aufraeumen/pruefe.sh`, `haenger.py`, `warum.py`) for places where he would stop without a reason.
### Rules for the helpers
Own worktree and own asset folder (`lktest/aussen/<area>/`, made by `lktest/aussen/neu.sh`); own files first, small additions in shared ones (`story_rooms.py`, `outdoor_room.py`, `acts.gd` PEOPLE, `town_houses.py`), never a change of how the other rooms work. New models: a folder of their own below `~/.landstalker_remake/assets/<area>_things/`, listed in your notes, not in `remake/models/`. Heavy jobs through `tools/slot.py` (`slot.py blender ..`, `slot.py land ..`). Never write into live files (`~/.landstalker_remake/assets/rooms`, `/landscape`), never `pkill -f`, no saves of the user. Commit often in your worktree, no push. Notes for the lead in `remake/lib/areas/<area>.md`: state of every room, flags, scenes, models, open points; nothing in HANDOFF / INDEX / LESSONS.

### State of the merge (2026-12-26; LIVE and on dev since 20:35, HANDOFF 0a841)
- ost, verla, destel are finished by the helpers and merged (`lktest/aussen/loesen.py`, `loesen2.py` = how the conflicts were settled). Notes per area: `lib/areas/{ost,verla,destel}.md`. The mountains 484 .. 492 with Zak belong behind the Greenmaze in the story (519 -> 484), they were only on the work list of destel.
- Places: all of Destel, lake shrine and mountains moved by (-960, -432, 0), woods and Greenmaze by (0, 0, -112) with their sea level, so that 519 and 484 meet; every such room is pinned in "anchors". No old room moved.
- Whole island built: `lktest/aussen/ganz/assets` (landscape + rooms + story.json, models are links; new models are already in the live folder, new names only).
- To do before it goes live: borders 519 / 484, 458 / 459, 458 / 457, 465 / 461, 447 / 443, 638 / 639 (roam, `irren.sh` with AS=ganz/assets and the scripts of arbeitskopie2), samples in the old rooms, `umweg.py`, load time and frame rate on the larger island, pictures of the new areas for the user, his OK for the new models. Then: dev = lead/aussen, copy rooms and landscape of ganz/assets to the live folder (backup first).
