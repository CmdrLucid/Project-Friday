# Area TIBOR (2026-12-26 / 27, branch agent/tibor, folder lktest/aussen/tibor): 533, 808 .. 815 / tree warps 510 .. 513, 534 .. 539 / Helga 479, 785 .. 802

Files: `lib/areas/tibor.py` (reader), `recipes/areas/tibor.py` + `recipes/tibor_rooms.py` (builder), `godot/areas/tibor.gd` + `.tscn`; Helga: `lib/areas/helga.py`, `recipes/areas/helga.py` (called by tibor.py); assets of its own: `tibor_rooms/` (one ground Dun510_Floor for all ten sons).  Trees: `game/near/trees/`.
Build: `lktest/aussen/tibor/skripte/bau.sh N ..` ONE AT A TIME (two builds of rooms with the same materials write the same picture files: broken PNG).  Test: `weg.sh NAME ROOM x,y FLAGS JOBS`, `enden_test.py` (outdoor ends), `paare.py` (warps),
`alle_tueren.py ROOM ..`, `film.sh` (pictures), `enden_ein.py` (writes the ways in and the trees into the outdoor files, can be run again).

## 1. Tibor
Who: the old speaking tree east of the Greenmaze road; something runs wild in his belly.  Outside: the great tree of 451; under its crown from the south or the east into 533.  He opens his mouth once the lithograph has been seen (4.1, thieves' hideout 224).
| room | state |
|---|---|
| 533 | built (trees of Codex), proven: three texts by flag, shut before 4.1, door <-> 815 |
| 815 814 813 812 811 810 808 809 | built, proven with real inputs: every stair both ways, every lift up and down, both switches, block of 811, gate of 810, stone of 808, knight fought down, scene, 36.7, chests 809 810 812 (2) |
Way: 815 lift -> 814 -> 813 (left) -> lift down 814 -> 813 (right) -> 812 -> 811 (switch: stone bridges the gap for 4 s) -> lift -> 810 (over the spiked ball, switch 14.7) -> lift (needs 14.6: the switch below, by the other lift of 811) -> 808 -> 809 knight -> over the chest up to the lift -> 808.

## 2. Tree warps
All ten built and proven; pairs 510 / 511, 512 / 534, 513 / 536, 535 / 538, 537 / 539: with one tree found shut, with both but before 36.7 shut, with all three open (also live while he stands there), both directions; state kept after leaving and after writing and reading a save.
FINDING WORKS BEFORE TIBOR: the found flag is set on entering in any case.  Outdoor ends: all ten and 451 -> 533 in and out by both sides (22 of 22).
| tree room | outdoors | tree there (was big_things/Big_Tree .44) | at |
|---|---|---|---|
| 510 | 561 | game/near/trees/Forest_Tree | 456,616 |
| 511 | 564 | " | 728,184 |
| 512 | 424 | " | 248,424 |
| 513 | 501 | " | 168,184 |
| 534 | 451 | " | 408,232 |
| 535 | 484 | " | 680,728 |
| 536 | 488 | " | 408,488 |
| 537 | 474 | " | 120,152 |
| 538 | 458 | " | 296,136 |
| 539 | 454 | " | 248,184 |
| 533 | 451 | game/near/trees/Forest_Large | 496,160 |
The way in, as in the original: no door outside; from the south (floor type 1) or the east (type 4) he walks under the crown.  The crown inside opens round the line of sight (tibor.gd CROWN).

## 3. Helga's quest
| room | state |
|---|---|
| 592 | the dog (character $04) says 01AE .. 01B3 once 36.4 is set, sets 39.4; before only barking; gone after 39.7.  Proven |
| 480 | with 39.4: the door falls shut behind him, Marty warns him, Helga makes him a dog, the hatch opens, 39.6.  After 39.7 the two live there (28.2 = second talk), the door is open.  Proven from the swamp (441) through the door |
| 479 | cellar, both ways; Saturn Stone on the table (only as himself: the crate as a step).  Proven |
| 785 786 787 792 797 | the four floors with their lifts, falls and all doors.  Proven (down, and up again by stepping from one lift to the other where they meet) |
| 788 .. 791, 793 .. 796 | every door and stair both ways, the lifts up to the stairs.  Proven |
| 798 799 800 801 | the four riddles solved with real inputs: 16.0 falling plates, 15.5 field of buttons, 15.6 ride on the rolling balls, 15.7 against the clock (there also the way back) |
| 802 | scene, the ball on Helga's head, he is himself again, 39.7, chest (Life Stock), the other button with its ball (41.0).  Proven |
Way: 479 -> 786 -> pit in the south west corner -> 785 -> pit in the north west corner -> 787 -> 788 -> 793 -> 792 -> 794 -> 799 (15.5) -> back, 789 -> 794 -> 792 -> 795 -> 800 (15.6) -> back, 790 -> 795 -> 792 -> 796 -> 801 (15.7) -> back, 791 -> 796 -> 792 -> 793 -> 798 (16.0)
-> back, over the last stone to the middle of 787 -> lift 792 -> lift 797 -> 802.  Walked by the robot in legs (each leg through several rooms), NOT in one single run.
The dog (`acts.gd` _into_dog, _no_dog, _as_dog; flag of our own "as_dog"): the model of the village dog; as CSA_0125 / g_LockPlayerActions = 7: no sword, picks nothing up, no menu (no quick things, no Friday either); he walks, jumps, treads on switches, opens chests, talks.
It ends in 802 (CSA_0129) and when a save is read in again.  He cannot leave: the hut stays shut until 39.7.

## Flags
35.0 .. 35.7 37.0 37.1 tree found (table in lib/areas/tibor.py FOUND) - 36.7 Tibor healed (809) - 14.6 14.7 switches of 810 - 4.1 lithograph (area thieves): opens Tibor.
36.4 (area ost, Cutter's whistle) - 39.4 the girl in Massan - 39.6 he is a dog, hatch - 15.5 15.6 15.7 16.0 switches of 799 800 801 798: stones of 787 - 17.0 17.1 buttons of 799 (the original uses story flags as a scratch pad there) - 39.7 Helga beaten - 41.0 button of 802 - 28.2 talked to Bell.

## Facts (address, name)
- $00A1A8 RoomFallDestination, $00A35A RoomClimbDestination: pairs of words (room, room), read by LoadRoomFallClimbDestinations $00A114.  Climb: 809 <- 808 <- 810 <- 811, 813 <- 814 <- 815, 786 <- 785 <- 787 <- 792 <- 797.
- $006388 HandleFloorElevator (floor type $0F): above g_RoomMaxHeight $FF1131 the room above.  $00634A HandleFloorPit: on a lift silently down.
- $005102 TreeWarpGfxSwapFlags, $004E46 CheckTreeWarpFlags; $004FEA RoomGfxSwapFlags has two entries for 533: always swap 3 (the face, shut), 4.1 -> swap 1 (open).  Behaviours 460 .. 469 = the sons, 646 = Tibor's voice, 647 = chest of 809.
- TA_70 (condition 112): he stands on cell (20, 17) of 533 looking west.  CSA_010A (scene 266, HiCutscene 10): 07D4 / with 4.1 07D5 07D6 / with 36.7 07D7.  CSA_010B (267): 07D8 .. 07DC.
- DoCustomRoomActions _Next23 / ContinueTreeWarpCheck: with the music $1D (room music 7, also 808 .. 815) every enemy is hidden once 36.7 is set.
- Word $4000 of the height map (void) = blocked at every height: the pits in the middle of 808 .. 814 can only be seen.

- GetFlagProgress (scriptflagcheck.asm) keeps THREE chapters: the third is Helga's (36.4, 39.4, 39.7); room_talk.py only knows the first: `_quest_talk` in acts.gd.  CS_003C = Marty (04C3 .. 04C6), CS_0004 = Bell.
- Behaviours 735 .. 738 = door, Marty, Helga in 480, Helga in 802; 740 .. 742, 894 the buttons and balls of 802; 687 .. 696 the buttons of 799; TA_01 (condition 1) counts every figure: Helga herself treads on the button.
- MoveDownTimed (797): so many passes, whatever is in the way; it was missing in acts.gd, tibor.gd `_command` has it.

## Ours, not as the original
Walls inside go up to 184 (there 112), the S and E walls, the lip of bark round the doors; camera in the clearings lower and farther (yaw 66, pitch -21, 19).  479: shelf, garlands, skulls from our furniture instead of the drawn ones.  The HUD still shows the sword of the dog.

## Shared files changed
areas.gd (area, folder, `form()`: ten rooms, one model), acts.gd AREAS, dungeon.gd + route.gd (`Areas.form`), lib/areas/__init__.py, robot.gd (jobs `ride:n`, `recorded`), acts.gd (`_quest_talk`, the dog, PEOPLE 63, `_wear`), castle.gd (480: `_command`, `_helga_door`, `_run`, WHO), story_rooms.py (ACTORS 480), town_rooms_data.py + godot/rooms/room480.json (hatch, way to 479), landscape.py (crown of the forest trees in `trunk()`, NATURE, one missing bound check that stopped the part build at the edge of a window), rooms/out{424,451,454,458,474,484,488,501,561,564}.json (tree, two exits each, no `houses` entry of the tree; the wrong
border exits 451 -> 533 and 454 -> 539 are gone).

## FOR THE LEAD
- story.json has to be made again (`tools/story_rooms.py`, then `--area tibor`): 480 has people with programs now.  `tibor_rooms/` to the live assets; rooms: `rooms.py install`, before that `dungeon_room.py` for 479 510 .. 513 533 .. 539 785 .. 802 808 .. 815.
- Land: done in my assets with `land.sh auto` (all ten outdoor rooms).  Ground of 451: 114 cells (x 22 .. 31, y -2 .. 9) from height 6 to 1: they had been read off the crown of the great tree and stood as a cliff behind it.  Robot: 22 of 22 ways in and out, random walk in 424 451 454 488: 0 everywhere; umweg.py as before.
- Music: room music 7 = $1D SND_MusicTreeWarp = piece 29 is not in assets/music: `tools/game_music.py` has to make it (PLACES needs an entry 0x1D with a quiet room of the trees, e.g. "533:33.0,34.0,0"; 29.wav + music.json); tibor.gd takes it as soon as the file is there, until then piece 3.
  acts.gd PIECES says 7: "37", RoomMusicLUT $002A32 [7] is $1D ($25 = 37 is entry 0): not changed, because finished rooms use it.
- Two builds of rooms with the same materials at the same time write the same picture files (broken PNG once): one at a time.

## Not tested
Tibor and Helga each in ONE run without test aids; fights only with the unhurtable robot, the knight of 809 also without (20 hearts more); frame rate; how hard 798, 800 and 801 are for a player (801 needed the sprint button); German / other languages of the names Helga, Marty, Tibor (written as they are).
