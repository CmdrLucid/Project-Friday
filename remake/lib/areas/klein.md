# Area KLEIN: the small gaps of the early game (2026-12-26; branch agent/klein, folder lktest/aussen/klein)

Files: `lib/areas/klein.py` (reader), `recipes/areas/klein.py` + `recipes/klein_rooms.py` (builder), `godot/areas/klein.gd` + `.tscn` (extends mine.gd).  Assets of its own: `klein_rooms/`, `cavern/dun803 .. 807`.
Scripts (lktest/aussen/klein/skripte): bau.sh N .. (each build in a folder of its own), hoehle.sh N .. (the cave), bild.sh, weg.sh NAME WHERE x,y "flags" "robot" (804 / out592 / room703).

## State
| rooms | state |
|---|---|
| 803 .. 807 cave behind Massan | built; one run of the robot from the trees of 592 over all five switches to 806, a second one from there to the boots: 592 <-> 804 both ways, falls 804 -> 803 -> 805, ladders 805 -> 803 -> 804 and down, all five switches with their blocks, fight 806, gates, 805 <-> 806 <-> 807, both chests, plank and ladder of 807, boots.  Compared in pictures of the running game.  Frame rate not measured |
| 532 tunnel 425 - Greenmaze 569 | built; robot: both ways out and in, vine rolled down (33.0), up it again, shut from below before that, the board read; compared in pictures |

| 703 660 (661) wholesaler at the docks, 695 698 the closed shop | built, compared in pictures of the running game (660 703); robot: whole side quest (below), all four goods of the one kind, one of the other, carrying a ware out, goods of the new shop bought, 660 empty after 38.1 |
| 663 .. 666 Casino Arthurlier | rooms, ways, people, bar built and compared in pictures; robot: down the well and up the rope, all three doors both ways, nobody gets past before 42.5, no way without ticket, ticket used up, board read.  The three GAMES are not built (user) |

## The side quest of the shop
698 (house behind 695, Mercator 630): from 20.0 on the sick keeper asks what to sell: yes to "drugstore" = 42.3, else odd goods; 42.2 and the Buyer Card (bag `buyer_card`).  641 / 642: the sailor on the steps to the storehouse bars the way; with 42.2 he hops aside (CSA_006D, 006E: 20.5, he stands at cell 18,14 from then on, DoCustomRoomActions _Next10).
703 -> 660: the goods of the kind he chose (CustomRoomActions1, room $0295); nothing is paid, "sent to your shop" (ShopPrice_08, Shop_08); as there, what was ordered lies there again until ALL four are ordered in one visit: 42.4 (TA_6A).  Then 695 is open (rooms 696 medicine / 697 odd goods), 698 has an empty bed, 27.5 he has said thanks.
From 38.1 on 660 is empty and the quest cannot be begun or finished any more, as there.

## Casino
General Arthur (51 = version 54) gives the Casino Ticket from 42.5 on (27.6 he has told of the casino; another one if it was lost before the door opened).  663: the man before the doors; ticket used up, 41.3, he steps to the wall for good.  Well: shaft of out630.json ("at" = where he lands), up the rope: `out.at` of room663.json.

## Games: what each needs (nothing of it exists; HOOK = klein_house.gd `game(g, name, who)`, name = "game" of the room file; it is asked when he speaks to the woman, true = it has taken over)
All: temp flag 1.0 = paid, the game may start; 1.1 = it runs; 1.2 = over ("See you again" 0811); 1.0 set: 080D "good luck".  XS_0122_1 asks yes / no, RemoveGold; too poor 080E, no 080F; won 0810 + gold, lost 0812.
- roulette (664): CSA_0132 -> XS_0122 (0809 .. 080C, 50 golds).  Ball = thing 1 (type 19, programs 745 / 746 in the ROM): starts when he stands on it (condition 1), CSA_012E a random number 10 .. 13 of bounces (MoveUntilCollision, TurnCW, speed 8), sound per cell (condition 116).  CSA_0133: stops with x in 2 6 10 and y in 4 8 12 (red plate) = XS_0123, 200 golds.
- race (665): CSA_0135 -> XS_0128 (0819 .. 081C, 50 golds).  He stands on one of the four boards (things 6 .. 9) behind a runner; condition 117 = he is on the line (cell 42, even rows), 1.1 starts; runners 1 .. 4: CSA_0136 speed 8 (2 of 100), 2 (28), 1 (70) for 1 .. 8 steps, again and again; condition 118 = who is first at cell 2: his board = 1.3; CSA_0134: XS_0129 200 golds or 0812.
- toss (666): CSA_0159 -> XS_0125 (0813 .. 0817, 20 golds, {Number} = record).  Chickens 2 .. 7 run in from the ledge over the wall (cells 37, 9 .. 39, height 4) after 1.1; start: condition 139 = he stands on the red plate (42,40); clock 9 x 200 passes; what lies in the pen (31 .. 32, 41 .. 42) counts and comes again (CSA_0157, byte 49), CSA_0158: 5 golds each, record in byte 59 (0818).
  Chest 191 (Dahl, cell 30,31) stands behind the wall at the end of that ledge, reached from the opening (step 32: a chicken as a step): ledge and chest are not built, the opening is there.

## Way of 803 .. 807 (as the programs of the ROM ask for it)
804 switch (16.1: block 1 of 805 comes down, the ball of spikes over the ledge goes up) -> pit -> 805 -> switch (16.4) -> ladders 805 -> 803 -> 804 -> pit again, steering SOUTH in the fall -> ledge of 803 -> switch there (16.2: block 2) -> pit -> 805 switch in the east (16.5) -> once more round, the way in the west -> switch (16.3: block 3) -> 806 (three blue lizards, gates shut as long as they stand) -> 807.
Open when: the cave door of Massan (592 cell 4,21) is shut by two sacred trees, only a sword with the Axe Magic (Mir's thanks) fells them: flags 47.7 and 48.0 (SacredTreeFlags $01ABA8).

## Flags (who sets them)
47.7 48.0 sacred trees of 592 (his sword) - 16.1 switch 804, 16.2 switch 803, 16.4 16.5 16.3 switches 805 - 33.0 vine of 532 (he stands at its edge) - see_807_4 (ours) the boots are taken

## Facts
- RoomClimbDestination $00A35A holds pairs (room, room above), 4 bytes each: 803 -> 804, 805 -> 803, 663 -> 630.  RoomFallDestination $00A1A8: 804 -> 803 -> 805, 630 631 632 -> 663.
- Chests 807: 216 Life Stock, 217 Dahl.  Condition 91 (TA_5B) = the cell at the edge in 532.
- Walkable lava (floor $29, HandleLava $006446) exists only in 251 263 264 (mines), 404 (not built) and 522; no room outdoors has any (searched in all height maps).
- Lava: about three hearts until 2026-12-27 (user in session 24: '3 passt'); since commit 40658804 traps harm with full strength (user in session 23: '1 ja'), so lava takes 5 to 7 hearts without armour. The two answers contradict each other: ASKED at the end of session 24.

## Fireproof Boots
Taken by touch (see.gd LIES_MORE 197).  `training.gd _lava_proof()` is the one place that asks for them (mine.gd, destel.gd).  Two bugs found: `shoes.gd` FIRE had no colour for "rubber", so they were never seen on Nigel (script error); "boots" was not in `place.gd _pack()`, so the choice was gone behind the next door and in the record.
Proven: loss with leather, none with them (251, 522); chosen in the menu; next room, record written and loaded, harness changed: still worn.  Picture AKTUELL_feuerstiefel.png.

## For the lead
- FALLING: `route.gd _ready` puts him on the floor of a new room at once, so nobody who falls into a room of dungeon.gd is ever seen falling, and who should hang on a ladder starts at its foot.  In 803 one must steer in the air, therefore klein.gd puts him back (`hangs_at`, `_shape_here`).  Only this area; the other dungeons (e.g. 726 -> 271, pits of the mines) still have the fault.
- SLIP: `env.sh` changes into the worktree, my relative path missed, and `cavern.py` wrote ten new files (dun803 .. 807) through the linked folder `assets/cavern` INTO THE LIVE FOLDER (23:10).  Nothing was overwritten, they were moved out at once.  Lesson: a folder a tool writes into must be a real folder with links to single files, never a link; paths absolute; hoehle.sh now refuses links.  The same trap waits in every helper folder made by neu.sh.

## Shared files changed
areas/__init__.py, areas.gd, acts.gd (lists); cavern.py (look "grotto", group 805 + 806, levels); dungeon.gd (sides of doors without walls also for this area); out_ost.gd `_strike` (592 too); rooms/out592.json (way to 804, "trees" instead of the two fixed trees), rooms/room592_cells.json (cells 4,21 4,22 open: the trees are bodies now);
place.gd, shoes.gd, training.gd, mine.gd, destel.gd (boots).

For the shop and the casino: castle.gd (Klein.talk, signs, "needs"), klein_house.gd (new), shop.gd ("when" / "until" lists, "rooms", "bye_when", deal "order", names), room.gd (`out.at`), route.gd (a shaft into a house room), mercator.gd (scenes 109 110, place of the sailor), menu.gd (seven things), place.gd (Short Cake as PostUseShortcake),
room_talk.py (SECOND, only filled by area klein), story_rooms.py (hook `story`), rooms/out630.json ("at" of the well).  Text file of the area: `story_rooms.py --area klein` -> story_klein.json (641 .. 644, 660 .. 666, 695 .. 698), must be made again after every change of story_rooms.py.
Tools of its own: lib/klein_rooms_data.py, recipes/klein_shells.py, tools/furnish_klein.py.

## Not as in the original / open
- Odd goods (user 2026-12-27): as in the Japanese version, Pink Book / Bunny-chan / bunny suit, effects in `place.gd _odd_thing`; the bag keeps the western names (spell_book, oracle_stone, short_cake). Anti Paralyze lies at the wholesaler (all four must be ordered) but is not sold in 695: the remake knows no paralysis.
- 660: the slanted iron rails of the stairs and 663: the round tops of the doors are left out; 665: the four monsters stand still.

## New models (wait for the user's OK)
klein_things/: Buyer_Card, Anti_Paralyze, Spell_Book, Death_Statue, Oracle_Stone, Short_Cake, Casino_Ticket (recipe klein_things.py, after the item pictures).  klein_rooms/: Room660 663 664 665 666 703.
The place with the mirror in 806 (part of Dun806_Floor).

## Land (2026-12-26, own asset folder)
`land.sh auto` after the merge of dev: 592 made new without a finding (seam 0.1 at most); 630 482 726 529 were made new as well (630: only the "at" of the well; the others were changed on dev).  Random walks 592 630 641: 0 everywhere.  The live island needs the same `land.sh auto` after the merge.
Contact sheet original | remake: lktest/aussen/klein/AKTUELL_klein.png.  NOT tested: a real pad, frame rate, the three rooms 663 .. 666 with a camera turned round, the quest played in one go with saving between its steps, 695 with an EkeEke full bag.
To the live assets: folders klein_rooms, klein_things, files cavern/dun803 .. 807, rooms/dun532 dun803 .. 807 and the room cells (rooms.py install), story_klein.json.
