# Area KAZALT (170 173, 737 .. 749): facts, plan, open points

Started 2026-12-27 (branch `agent/kazalt`, worktree `lktest/aussen/kazalt`). State: facts read, NOTHING BUILT yet. Cells below = map cells of the reader (raw number of the connection table minus 12).

## The way
- 486 (mountains, Eye of Gola on the stage, flag 42.6) -> 148 -> King Nole's cave of the prologue -> 165 -> 170 (teleporter) -> 173 -> 739 -> 737 Kazalt -> 738 -> 355 labyrinth.
- 170 and 173 are the same map and the same picture (tileset 10, palette 31): build once. The warp pad is cell (11, 11) of both. 170 -> 173 plays the great effect (NoleWarp, DoVisualEffect 7 / 8, sound SND_KazaltWarp); HandleFloorWarpPad asks for room 170 only, so the way back from 173 is the ordinary pad effect.
- 171 joins 165 with 637 and 172; 172 leads to 404, 410 and 422 of the labyrinth: belongs to the labyrinth, not to Kazalt.

## Rooms
| room | what | people |
|---|---|---|
| 737 | the town, in a cave: walks on two levels round a sunk court with a pond, bridge over the water, rope railings, eight doors and two cave mouths | nobody outside |
| 738 | passage to the labyrinth, blue crystal walls, green floor | - |
| 739 | grove between the teleporter hall and the town, two pillars at the door | - |
| 740 | empty house | - |
| 741 742 743 744 | houses | one each (type 132) |
| 745 746 | inn, its beds | keeper (type 72) |
| 747 748 | shop, room behind it (empty) | type 132, "just house-sitting" |
| 749 | church | makeshift priest (type 132) |
Doors of 737: 741 (8,17), 749 (8,24), 743 (8,33), 738 (8,39), 747 (14,19), 740 (19,14), 742 (24,8), 745 (35,8), 744 (45,14), 739 (51,9).

## What is there already
- Compared cell by cell and tile by tile with 592 finished rooms: 742 = 527 and 745 = 526 (the hermits, `destel_rooms_data.py`), height map and picture the same. No other room of Kazalt is a copy.
- The other houses: log and stone walls, plank beds, hides, shelves, jars as in Destel (`destel_rooms_data.py`, `furnish_destel.py`).
- Measured light shapes of 737 for the classic game: railings (`recipes/railing_737/`), arch bridge (`recipes/bridge_737.py`), MODELS.md.

## Scene in 170 (behaviours 642 .. 645)
Four figures (types 112, 118, 128, 79) act one after the other through the flags 1.0 .. 1.4 (of the scene only); at the end 39.1 is set, from then on they are gone (hide rule of the room). Starts by itself when he comes in (cutscene 255, PlaybackInput 46). Who is who and the lines: still to be read from the cutscene table.

## Open points
- 486 -> 148 has to be opened (destel.md); 148 plays the scene with the bird when he comes from 486 (route.gd `_arrive_here`).
- The exits 165 -> 170 and 165 -> 171 do not exist in the remake yet.
- Whether King Nole's cave can be walked from 148 to 165 a second time (raft rides, falling blocks) is not checked.

## King Nole's cave the second time (user 2026-12-27; read and watched in the running original)
- Once 42.6 is set (Eye of Gola) the table $00A3D8 swaps 149 151 153 157 144 146 159 163 165 for 150 152 154 158 145 147 160 164 166: same maps, now with enemies. Not in the remake yet: `dungeon_room.py` gives the rooms of NOLE no "variants".
- 160: the six plates lie low (64), the ball sticks in the pit (cells 12 .. 13, 38 .. 39, z 0, top 32 = level with the floor before it). He walks over it and over the two blocked cells (12, 40) (13, 40) (height 2) to the chest: in the original without a jump. In the remake those two cells must be free in 160 and stay shut in 159.
- The chest there: content byte 62 = Life Stock in the running game (US ROM), not a key. The content table of the reader gives 63 for the versions: it has to use the number of the first version (159 -> 31).
- Way on: the door 159 / 160 (12, 30) -> 161 -> 163 -> 165 -> 170. NO KEY IS NEEDED (tested in the running original 2026-12-27, asked by the user): on the first visit (159) it is shut and has no entry that could open it; in 160 it stands open as soon as flag 0.4 is set (LockedDoorGfxSwapFlags $0050B8: room 160, flag 0.4 = he woke up in Massan, start of the game). Without 0.4 it is shut in 160 too. In the remake: 159 stays shut (dungeon.gd), 160 has "unlock" 0.4; saves that began without the opening may lack 0.4: set it there. The chest keeps Life Stock only. 165 has the platform 93 (falls and comes back) and two gates 104 that open when all enemies are beaten.
- FIXED here: 159 all six plates lose their hold in the same pass as soon as one does (TA_00 $010F56; acts.gd `_all_give_way`); the great ball (type 20) gives no help of 4 units to a jump (dungeon.gd `step`), he cannot get over it. Robot: before / after, `lktest/aussen/kazalt/skripte/weg.sh`.
- Chest of 160 opened in the running original (2026-12-27, picture): 'Found Life Stock.', the hearts go from 5 to 6.
- Models of Codex to be used for the bosses: Ifrit = assets/monsters/ifrit02 (2026-12-27 03:27, the newest), Spinner = assets/monsters/spinner01 (2026-12-26). The versions in game/near/monsters are the older ones: not changed yet.

## State 2026-12-27, end of the day
- By robot, piece by piece: 486 (Eye of Gola, flag 42.6, the goddess moves 16 aside) -> hatch -> 148 -> 150 .. 166 -> 170 -> plate -> 173; back 148 -> 486 too (out_destel.gd HATCH, `_use_here`). Not run in one go, the ledge 158 (crate) not climbed.
- FIXED the same evening: the scene of 170 runs with all 40 lines (palace.gd TELE, WHO_SAYS); he arrives on the plate itself (mir.gd `e.at`, all plates). Arches of the palace: palace_things/Arch_Palace.
- BUILT: 737, 739 (`lib/areas/kazalt.py`, `recipes/areas/kazalt.py`, `godot/areas/kazalt.*`) and the houses 740 .. 749 (`lib/kazalt_rooms_data.py`). All 14 ways of 737 / 738 / 739, all house doors and the inner doors 745 / 746 and 747 / 748 pass by robot in both directions.
- The water of 737 (cells of kind 'b') is the lake of the cave itself, 7 units under the paving (`cavern.py` WELL_LEVEL[737], `board`): a sheet of its own looked dead.
- Only approximate: walls of the houses mixed of stone and log; the house doors in the town are plain arches (drawing: grey door slabs of stone); lamps and crosses at 749 not built; a dark sliver over the western arch of 739. Not tried: buying, sleeping, saving in 747 / 745 / 749.
- Pictures: use the camera of the game (robot without `cam`): the free camera of the test does not stand behind him in the town and goes into the walls of the court.
