# Area TIBOR (2026-12-26 / 27, branch agent/tibor, folder lktest/aussen/tibor): 533, 808 .. 815 / tree warps 510 .. 513, 534 .. 539 / Helga 479, 785 .. 802

Files: `lib/areas/tibor.py` (reader), `recipes/areas/tibor.py` + `recipes/tibor_rooms.py` (builder), `godot/areas/tibor.gd` + `.tscn`; assets of its own: `tibor_rooms/` (one ground Dun510_Floor for all ten sons), `tibor_things/` (trees).
Build: `lktest/aussen/tibor/skripte/bau.sh N ..` ONE AT A TIME (two builds of rooms with the same materials write the same picture files: broken PNG).  Test: `weg.sh NAME ROOM x,y FLAGS JOBS`, `enden_test.py` (outdoor ends), `paare.py` (warps),
`alle_tueren.py ROOM ..`, `film.sh` (pictures), `enden_ein.py` (writes the ways in and the trees into the outdoor files, can be run again).

## 1. Tibor
Who: the old speaking tree east of the Greenmaze road; something runs wild in his belly.  Outside: the great tree of 451; under its crown from the south or the east into 533.  He opens his mouth once the lithograph has been seen (4.1, thieves' hideout 224).
| room | state |
|---|---|
| 533 | built (Codex trees), proven: three texts by flag, shut before 4.1, door <-> 815 |
| 815 814 813 812 811 810 808 809 | built, proven with real inputs: every stair both ways, every lift up and down, both switches, block of 811, gate of 810, stone of 808, knight fought down, scene, 36.7, chests 809 810 812 (2) |
Way: 815 lift -> 814 -> 813 (left) -> lift down 814 -> 813 (right) -> 812 -> 811 (switch: stone bridges the gap for 4 s) -> lift -> 810 (over the spiked ball, switch 14.7) -> lift (needs 14.6: the switch below, by the other lift of 811) -> 808 -> 809 knight -> over the chest up to the lift -> 808.

## 2. Tree warps
All ten built and proven; pairs 510 / 511, 512 / 534, 513 / 536, 535 / 538, 537 / 539: with one tree found shut, with both but before 36.7 shut, with all three open (also live while he stands there), both directions; state kept after leaving and after writing and reading a save.
FINDING WORKS BEFORE TIBOR: the found flag is set on entering in any case.  Outdoor ends: all ten and 451 -> 533 in and out by both sides (22 of 22).
| tree room | outdoors | tree there (was big_things/Big_Tree .44) | at |
|---|---|---|---|
| 510 | 561 | tibor_things/Forest_Tree | 456,616 |
| 511 | 564 | " | 728,184 |
| 512 | 424 | " | 248,424 |
| 513 | 501 | " | 168,184 |
| 534 | 451 | " | 408,232 |
| 535 | 484 | " | 680,728 |
| 536 | 488 | " | 408,488 |
| 537 | 474 | " | 120,152 |
| 538 | 458 | " | 296,136 |
| 539 | 454 | " | 248,184 |
| 533 | 451 | tibor_things/Forest_Large_Tree | 496,160 |
The way in, as in the original: no door outside; from the south (floor type 1) or the east (type 4) he walks under the crown.  The crown inside opens round the line of sight (tibor.gd CROWN).

## Flags
35.0 .. 35.7 37.0 37.1 tree found (table in lib/areas/tibor.py FOUND) - 36.7 Tibor healed (809) - 14.6 14.7 switches of 810 - 4.1 lithograph (area thieves): opens Tibor.

## Facts (address, name)
- $00A1A8 RoomFallDestination, $00A35A RoomClimbDestination: pairs of words (room, room), read by LoadRoomFallClimbDestinations $00A114.  Climb: 809 <- 808 <- 810 <- 811, 813 <- 814 <- 815, 786 <- 785 <- 787 <- 792 <- 797.
- $006388 HandleFloorElevator (floor type $0F): above g_RoomMaxHeight $FF1131 the room above.  $00634A HandleFloorPit: on a lift silently down.
- $005102 TreeWarpGfxSwapFlags, $004E46 CheckTreeWarpFlags; $004FEA RoomGfxSwapFlags has two entries for 533: always swap 3 (the face, shut), 4.1 -> swap 1 (open).  Behaviours 460 .. 469 = the sons, 646 = Tibor's voice, 647 = chest of 809.
- TA_70 (condition 112): he stands on cell (20, 17) of 533 looking west.  CSA_010A (scene 266, HiCutscene 10): 07D4 / with 4.1 07D5 07D6 / with 36.7 07D7.  CSA_010B (267): 07D8 .. 07DC.
- DoCustomRoomActions _Next23 / ContinueTreeWarpCheck: with the music $1D (room music 7, also 808 .. 815) every enemy is hidden once 36.7 is set.
- Word $4000 of the height map (void) = blocked at every height: the pits in the middle of 808 .. 814 can only be seen.

## Ours, not as the original
Walls inside go up to 184 (there 112), the S and E walls, the lip of bark round the doors; camera in the clearings lower and farther (yaw 66, pitch -21, 19).

## Shared files changed
areas.gd (area, folder, `form()`: ten rooms, one model), acts.gd AREAS, dungeon.gd + route.gd (`Areas.form`), lib/areas/__init__.py, robot.gd (jobs `ride:n`, `recorded`), rooms/out{424,451,454,458,474,484,488,501,561,564}.json (tree, two exits each, no `houses` entry of the tree; the wrong
border exits 451 -> 533 and 454 -> 539 are gone).

## FOR THE LEAD
- Land round 451: rooms/out451.json "ground" has height 6 on cells x 22..31, y -2..9 (read off the crown of the great tree): that is a cliff behind the tree which the original does not have; should be 1 like the lawn before it.  I left it alone.  And `landscape.py` main(): `trunk()` takes 53 units round a
  thing named *_Tree.glb as crown; the new trees stand 36 units farther south east than the old model (on their trunk), so crown cells north west of them are up to 68 away (Large: 101): give trunk() the old middle (x - 36, y - 36, r 53; Large: (456, 120), r 90) or their +48 comes out as steps in the lawn.
- Music: room music 7 = $1D SND_MusicTreeWarp = piece 29 is not in assets/music: `remake/tools/game_music.py` has to make it (29.wav + entry in music.json); tibor.gd takes it as soon as the file is there, until then piece 3.  acts.gd PIECES has 7: "37", RoomMusicLUT $002A32 [7] is $1D (37 = $25 is entry 0).
- Models that wait: tibor_things/{Tibor_Closed,Tibor_Open,Warp_Closed,Warp_Open} (tree_study/01), Forest_Tree, Forest_Large_Tree (tree_study/03 Forest_Tree, Forest_Large): the user's choice, candidates for remake/models/.
