# Area KLEIN: the small gaps of the early game (2026-12-26; branch agent/klein, folder lktest/aussen/klein)

Files: `lib/areas/klein.py` (reader), `recipes/areas/klein.py` + `recipes/klein_rooms.py` (builder), `godot/areas/klein.gd` + `.tscn` (extends mine.gd).  Assets of its own: `klein_rooms/`, `cavern/dun803 .. 807`.
Scripts (lktest/aussen/klein/skripte): bau.sh N .. (each build in a folder of its own), hoehle.sh N .. (the cave), bild.sh, weg.sh NAME WHERE x,y "flags" "robot" (804 / out592 / room703).

## State
| rooms | state |
|---|---|
| 803 .. 807 cave behind Massan | built; robot in several runs, not one: 592 <-> 804 both ways, falls 804 -> 803 -> 805, ladders 805 -> 803 -> 804 and down, all five switches with their blocks, fight 806, gates, 805 <-> 806 <-> 807, both chests, plank and ladder of 807, boots.  Not seen: pictures of the running game, frame rate |
| 532 tunnel 425 - Greenmaze 569 | built; robot: both ways out and in, vine rolled down (33.0), up it again, shut from below before that, the board read |

## Way of 803 .. 807 (as the programs of the ROM ask for it)
804 switch (16.1: block 1 of 805 comes down, the ball of spikes over the ledge goes up) -> pit -> 805 -> switch (16.4) -> ladders 805 -> 803 -> 804 -> pit again, steering SOUTH in the fall -> ledge of 803 -> switch there (16.2: block 2) -> pit -> 805 switch in the east (16.5) -> once more round, the way in the west -> switch (16.3: block 3) -> 806 (three blue lizards, gates shut as long as they stand) -> 807.
Open when: the cave door of Massan (592 cell 4,21) is shut by two sacred trees, only a sword with the Axe Magic (Mir's thanks) fells them: flags 47.7 and 48.0 (SacredTreeFlags $01ABA8).

## Flags (who sets them)
47.7 48.0 sacred trees of 592 (his sword) - 16.1 switch 804, 16.2 switch 803, 16.4 16.5 16.3 switches 805 - 33.0 vine of 532 (he stands at its edge) - see_807_4 (ours) the boots are taken

## Facts
- RoomClimbDestination $00A35A holds pairs (room, room above), 4 bytes each: 803 -> 804, 805 -> 803, 663 -> 630.  RoomFallDestination $00A1A8: 804 -> 803 -> 805, 630 631 632 -> 663.
- Chests 807: 216 Life Stock, 217 Dahl.  Condition 91 (TA_5B) = the cell at the edge in 532.
- Walkable lava (floor $29, HandleLava $006446) exists only in 251 263 264 (mines), 404 (not built) and 522; no room outdoors has any (searched in all height maps).
- Lava costs about three hearts here, not five: the remake halves what THINGS do (dungeon.gd `_power`).  User 2026-12-26: stays so.

## Fireproof Boots
Taken by touch (see.gd LIES_MORE 197).  `training.gd _lava_proof()` is the one place that asks for them (mine.gd, destel.gd).  Two bugs found: `shoes.gd` FIRE had no colour for "rubber", so they were never seen on Nigel (script error); "boots" was not in `place.gd _pack()`, so the choice was gone behind the next door and in the record.
Proven: loss with leather, none with them (251, 522); chosen in the menu; next room, record written and loaded, harness changed: still worn.  Picture AKTUELL_feuerstiefel.png.

## For the lead
- FALLING: `route.gd _ready` puts him on the floor of a new room at once, so nobody who falls into a room of dungeon.gd is ever seen falling, and who should hang on a ladder starts at its foot.  In 803 one must steer in the air, therefore klein.gd puts him back (`hangs_at`, `_shape_here`).  Only this area; the other dungeons (e.g. 726 -> 271, pits of the mines) still have the fault.
- SLIP: `env.sh` changes into the worktree, my relative path missed, and `cavern.py` wrote ten new files (dun803 .. 807) through the linked folder `assets/cavern` INTO THE LIVE FOLDER (23:10).  Nothing was overwritten, they were moved out at once.  Lesson: a folder a tool writes into must be a real folder with links to single files, never a link; paths absolute; hoehle.sh now refuses links.  The same trap waits in every helper folder made by neu.sh.

## Shared files changed
areas/__init__.py, areas.gd, acts.gd (lists); cavern.py (look "grotto", group 805 + 806, levels); dungeon.gd (sides of doors without walls also for this area); out_ost.gd `_strike` (592 too); rooms/out592.json (way to 804, "trees" instead of the two fixed trees), rooms/room592_cells.json (cells 4,21 4,22 open: the trees are bodies now);
place.gd, shoes.gd, training.gd, mine.gd, destel.gd (boots).

## New models (wait for the user's OK)
The place with the mirror in 806 (part of Dun806_Floor).
