# Area DESTEL (outdoors 2): state, facts, open points

Files: `rooms/out<N>.json` + `room<N>_cells.json`, `rooms/land_destel.json`, `godot/areas/out_destel.gd` (scenes, water of its own, platforms, "lying" things), `recipes/destel_things.py` (models, local `destel_things/`),
`recipes/destel_rooms.py` + `lib/destel_rooms_data.py` + `tools/furnish_destel.py` (insides, shells local `destel_rooms/`), people / lines / hide rules by `tools/story_rooms.py` (list DESTEL).

## State per room (P = proven by headless robot runs, 2026-12-26; everything also looked at beside the ROM picture unless noted)
| rooms | state |
|---|---|
| 471 | not built: belongs to the mines 236; 472 has the cave mouth to it, the exit is prepared |
| 472 476 473 478 482 726 | P borders both ways, lift of 473, both lifts of 478, jump of 482, chests 472 473 482, sign of 478, a talk in the village |
| 481 with 517 516; 727 .. 736; 491 | P every door and inner way both ways, the ladder of 517, buying in 733, thief gone from 730 and new words of 491 after 42.0 |
| 483 488 489 490 525 | P borders, chests of 490, the ring of 483, both scenes of the duke, the chest of 483 (its nook beside the stairs lies on the border: out_destel.gd NOOK) |
| 501 .. 505, 522, 523, 526 527 | P the three climbs (platforms, lift, lever 503), Statue of Gaia -> 39.2 -> bridge of lava -> door of the shrine; 503 <-> 526 <-> 527.  The door leads to 308 (not built), 501 -> 513 is a tree way |
| 514 508 515 509 541 542 545 | P borders, chests and sign of 515.  545: the hole (vine) is the way up out of the well cave 290 (not built): he drops 32 deep and jumps out again |
| 492 487 486 485 484 518 | P all borders both ways, all chests, gaps of the bridge jumped, Zak on the bridge and the fight.  484 -> 519 belongs to the woods (ost), 484 -> 535 is a tree way |
| 546 .. 555, 522 | P all ways and chests; pictures of 522 548 549 553 only |
| 148 | untouched, prologue 148 -> 149 still runs.  486 -> 148 is not opened, see below |
Random walks (roam 4000): 2 to 3 seeds in every outdoor room, no 'no ground in', no 'over the ground', 0 script errors (last trial land but one; the last one only lowered the south and east rim of 486).
No way round the climbs 473 478 482 502 503 504 525 486 (umweg.py on the trial land).

## Flags and scenes
- 40.7 (28.7): 488, he steps on the end of the landing stage: the duke mocks him from his raft and sails; afterwards 488 is empty.
- 42.0 (2A.0): 525, he stands on top of the rock: the five rafts land at the shrine, the duke and his men go in.  From then: the thief of 730 and the men of 731 / 735 are gone from their rooms, two of them stand in 726; stage 28.
- 39.2 (27.2): Statue of Gaia used in 522 (two lie there in chests, ItemUseGaiaStatue); opens the 'late' cells and the model Lava_Bridge of 523.
- 42.7 (2A.7): 486, on the bridge (cells x >= 29, y = 33, height 240): Zak flies in, talks, dives, is stopped, flies north.  He comes whenever 42.7 is not set, also before the shrine, as in the original.
- 39.0 (27.0): 492, needs 42.7; he is spoken to at stage 29 (flag 42.5, set in the Lake Shrine), fights as an enemy of type 133 (values and moves of the ROM: axe throw, dive, strokes; out_destel.gd) and gives in below health $6400: Eye of Gola (bag gola_eye).
- 42.6 (2A.6), not built: Eye of Gola used on the stage of 486 (cells 43 .. 45, 31 .. 35, height 32): the goddess moves aside, the way to 148.  Coming from out486, 148 would play the scene with the bird (route.gd _arrive_here).
- Lava (floor $29) five hearts by the remake's scale and back to the last firm ground; the place before the goddess ($2E) heals.
- Things that lie about: Mars Stone (item 13, 483), Moon Stone (14, 553).  The menu has no choice of rings yet: the first one is shown as worn; the Mars Stone keeps poison away as soon as he has it, the Moon Stone does nothing (no hallucination in the remake).  Restoration (46) cures poison.  Gaia Statue elsewhere (enemies): still nothing.

## Land
- Rooms of the mountains do not close on their maps: 518 and 484 lie 28 cells further east (anchor 518), longer ways 486 / 487 -> 518, three flights 485 -> 484 (270 lower).
- 483 and 508 are one map; the low part of 488 belongs to 483 (one room has one water).  Lake = "lake" cells and "pools" (sheets) of 488 490 523.
- land_destel.json: "narrow" = no ramps under a cliff, "steps" = no ramps on the room's own map.

## Local models (wait for the user's OK, not in remake/models)
~/.landstalker_remake/assets/destel_things/: House_Destel_A B C C2 D D2 E, Inn_Destel, Well_Destel, Stair_Posts, Bed_* (flower beds), Lake_Shrine, Lava_Bridge, Ledge_517, Plank_Bed, Hide_Grey, Straw_Seat, Restoration, Mars_Stone, Moon_Stone, Vine_Shaft, Ladder_96, Nole_Arcade, Nole_Wall, Nole_Stage.
~/.landstalker_remake/assets/destel_rooms/: Room<N>_Floor / _WallN W S E of 14 rooms (recipes/destel_rooms.py).
Only in the asset folder of this worktree (lktest/aussen/destel/assets), to be made again after the merge: rooms/dun522 dun546 .. 555.json (`dungeon_room.py`), dungeon_rooms/Dun522_* Dun546_* .. Dun555_* (`ROOM=N build_asset.py dungeon_rooms`), room<N>_cells.json of 491 516 517 526 527 727 .. 736 (`room_cells.py`), story.json (`story_rooms.py`).

## Open points
- acts.gd _setup_story takes the hide rules with 'from here on all' (third value True) for one entity only; for the rooms here story_rooms.hidden() spells them out, 52 85 98 454 644 have such rules too.
- areas.gd: "destel" is in LIST, not in OPEN: 522 and the caves open only with LANDSTALKER_GODOT_AREAS=1 until the lead adds it.
- 523: two thin spikes of rock beside the terrace of the shrine.  The arches at the doors of 522 are brown, not red.
- 484: the big tree stands without its way in.
