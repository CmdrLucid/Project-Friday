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
