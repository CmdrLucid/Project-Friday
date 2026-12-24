# Area kerker: crypt of Mercator, dungeon under the castle, tower

## STATE / NEXT STEP (keep current, commit along)
- DONE (built, robot): crypt 647..659 with all riddles, ferry, Dexter, armlet; house 667 <-> 646.
- IN WORK: 646 needs its own look (walls style "brick" of recipes/town_rooms.py, wooden stairs, shelf with skulls, jars); then contact sheet original | remake of the crypt.
- OPEN: dungeon 36 37 93 104..110 640, tower 34 35, story scenes (Zak, Lara, Arthur), changes in castle and town.
- NEXT STEP: kit "keep" / "cellar" in recipes/areas/kerker.py = walls through town_rooms.wall_on, then the nine rooms of tileset 15.
- Scratch and scripts: ~/Project-Friday-Test/lktest/raeume_agenten/kerker/arbeit: bau.sh ROOM.. (read + build), foto.sh NAME COLS kerker/652:45,-30,20[:x,y,h[:flags]], robo.sh NAME kerker/655 x,y,h FLAGS "jobs", raetsel.sh a|b|c|d (riddles), alle_tueren.py ROOM.., texte.py r ROOM / c CUT, wer.py FLAGBYTES SCENES (who sets which flag), karte.py, zeig.py, zwei.py / raster.py (cuts of the original).

## Table of the rooms
| room | what | exits | special |
|---|---|---|---|
| 646 | cellar below the old man | 667 stairs, 647 S | sets 20.2 |
| 647 | great hall, lake | 646, eight chambers, 649 | tablets 0..7 = whose room; ferryman (types 35, 53) once 21.0..21.7 are set; chest 185 life stock |
| 655 Betty Ross | slimes 60 61 62 fall after the tablet | 647 | 21.0: white first, then blue, then brown (order of the ROM) |
| 654 Ruby Silent | two slimes | 647 | 21.1: no jump, stroke or blow for 960 passes |
| 653 Jack Skywalker | stairs nobody sees (12..16,5), (16,6..8) | 647 | 21.2: stand on (16,8) |
| 659 Maria Hysterica | ball, yellow orc | 647 | 21.3: win without the sword (throw the ball) |
| 658 Jim Bright | switch that can be carried, four orcs | 647 | 21.4: stand on the switch beside a bowl; elsewhere the orcs fall |
| 657 Larson E. | four empty chests, four orcs | 647 | 21.5: open none for 960 passes |
| 652 Dirk the Dark | four skeletons | 647 | 21.6: beat number 0 first, the others dissolve |
| 648 Whodini | crate | 647 | 21.7: from the crate up and through the wall behind the tablet |
| 656 guardian | red mummy asks | 647 | 22.2 |
| 649 | corridor | 647, 650 | |
| 650 Dead and End | Dexter burns (40.6), ball of fire opens the gate | 649, 651 | 7.3: read the tablet, stand before the gate (9..10,4) |
| 651 | green mummy 'beside itself', gate shuts | 650 | chest 186 armlet, 20.6 when he has it |

## Facts (disassembly)
- The trap door in 667 opens with 20.0 (RoomGfxSwapFlags $004FE6 entry 667); 638's passage by the fountain with 14.1; 93's ladder with 40.2; 44 with 32.7; 91 with 12.2.
- `DoCustomRoomActions $019B5C` 647: 21.0..21.7 all set -> 22.3; Player_X < $21: sprites 2 3 away (20.6 not set) or sprite 1 away (20.6 set); else sprites 0 1 away.
- Behaviour command $2A MoveRandomTime has TWO numbers (least, most): `EB_MoveRandomTime`; the reader took one, corrected in tools/dungeon_room.py.  SetTarget = x word, y word in map units + 192.
- CSA_0079..0081, 00CC, 00E6 = what a tablet starts; CSA_007B puts the bowls out (tile swaps); CSA_00E8 moves the hit box of the mummy (651) by 64 units to the east of what is seen; CSA_00E7 fire ball = one heart.
- Recorded ways (InputPlayback $01085E): 33 east 20; 34 north 8, jump, west 33; 38, 39 south 9; 42 west 9.
- The armlet lies in the bag as "armlet"; Mir Tower takes it (CSA_0087).
- Damage of a thrown thing: taken as one stroke of the sword (not looked up).

## The way of the story here
20.0 night over -> trap door 667 -> crypt -> armlet -> Mir Tower -> 23.7 back; throne room 53: the duke drops him (19.0) -> 40 -> .. 81 Kayla (19.1) .. 72 (32.0) -> 90 (32.1) -> 104 (32.2) -> 105 (32.3) -> 107 -> 108 Zak and Lara (32.4) -> 109 -> 110 -> 35 Zak flies off with her (32.5) -> jump -> 34 -> 32 / 33.  From 32.5 on the castle is empty / occupied (rooms 54 58 62 64 66 69 75 79 84 87 89 95 99 102), 84: Arthur (32.6) -> 93: slash the armour (40.3 -> 40.2 ladder) -> 106 key -> 638 / 639 -> 640 switch (14.1) -> passage to Greenmaze by the fountain.
The rooms 38..50, 72, 76, 80..82, 90..92, 639 between them are NOT in this area's list and not built (tileset 6 and 15, the kits here fit).
