# Area kerker: crypt of Mercator, dungeon under the castle, tower

## KERKER READY TO OPEN (2026-12-24 night)
One robot run without a failure (scratch ganz.py): castle door 55 (flags 18.1 20.0 20.6 23.7) -> the butler leads him 57 - 61 - 53 -> the duke (19.0), all jewels taken -> falls 40 - 80 - 91 -> 92 (12.2) -> board up to 81 (19.1) -> 80 -> 82 (15.4) -> board up to 49 -> 40 -> 39 -> 41, 42 (19.2, key 10), 43 (19.3), 44 (32.7), 45 -> 38 (7.2 key door) -> 37 -> 76 -> 38 above (chest 9) -> 47 -> 48 (11.6) -> 50 (11.5) -> 46 -> 72 (32.0) -> 90 (32.1) -> 104 (32.2) -> 105 (32.3) -> 107 -> 108 (32.4) -> 109 -> 110 -> 35 (32.5) -> 34 -> court 32.  Helped: enemies felled by the test command `kill`, `god` on; between the night (20.0) and 23.7 lies Mir's tower (other area).
`OPEN := ["crypt"]` opens 646..659, `OPEN := ["kerker"]` everything (and turns 63 78 83 into 64 79 84 from 32.5 on).  Hanging skeleton of 41 is still missing.  The story file is needed: `story_rooms.py --area kerker`.

## STATE / NEXT STEP (keep current, commit along)
- **CRYPT READY TO OPEN** (2026-12-24 night): one run without a failure at the right speed: 630 -> 667 -> 646 -> 656 -> all eight riddles through the real doors -> ferry -> 649 -> 650 (40.6, 7.3) -> 651 armlet (20.6) -> ferry back -> chest 185 -> 646 -> 667 -> 630 (scratch: weg.sh).  `OPEN := ["crypt"]` in areas.gd opens only 646..659.  Mended on the way: the empty chests 187..190 stood open (riddle 657 could not be won); dungeon.gd `_load_busy` froze every walk of a scene (ferry, tower 35).
- DONE and proven by robot: crypt 646..659: all doors, all eight riddles (also wrong solutions of 655 654 652 657 659), 656, ferry both ways, Dexter (40.6), gate 7.3, mummy, chest with armlet, 20.6; house 667 <-> 646 (only from 20.0 on).
- DONE and proven: doors of 37 104 105 107 108 109 110 93 640 and 74 <-> 36, 83 <-> 93; chests 106 (key), 108 (life stock); 104 four knights + gate (32.2); 105 two knights (32.3); 108 Zak and Lara run through to 32.4; fall 35 -> 34 -> 32.
- BUILT, not proven: 36 -> 37 behind the three crates (lifting works, the third one was never put down in the test); 108 second scene (Lara runs back in, condition 78) was never looked at.
- DONE since: 35 (the door that shut stood in him; dungeon.gd held him), 36 -> 37 behind the crates, second scene of 108 (comes again every time he goes to the north door, as TA_4E does), 84 Arthur (32.6), 93 armour (40.3 -> 40.2) and ladder to 106, fall back, 79 and 64 occupied by knights (walls of the houses 78, 63), 640 switch (14.1).
- OPEN: 638 (fountain, passage of 14.1, key door 7.6 to 639) and 639 are outdoor rooms that nobody has built (633 leads to them): a room for tools/outdoor_room.py; chest 11 or 12 in 47: one of the two opened by the robot, the other not tried (15 16 in 90 opened); the other rooms of the occupied castle (54 58 62 66 69 75 87 89 95 99 102) are the empty houses as before.
- NEXT STEP: build 638 and 639.
- New models, user OK 2026-12-24 ('Neue Modelle freigegeben'), in git: kerker_things Bowl_Fire, Bowl_Cold, Armlet, Fireball, Hatch_Shut, Hatch_Open, Far_Pine, Ladder_Tower, Shackles, Throne_Pit.  The hatch in 667 lies on the floor (raised frame), the floor of the house was not cut open because its model is shared.
- Shared files changed: tools/dungeon_room.py (MoveRandomTime two numbers), tools/furnish.py (ways with dun / flag, things by flag), lib/town_rooms_data.py 667, lib/castle_rooms_data.py 74 83, rooms/room667 74 83.json, godot acts.gd (MoveRandomTime, SetTarget, MoveToTarget, TileSwap / DecayFlash hooks, MakeHostile for things, dir_nr, people 35 37 118), dungeon.gd (to_room, fall outdoors, fall into a room that is not built, own place for every wall of a room with runs), route.gd (way into a house, arriving by a fall), room.gd (ways into dungeon rooms, pieces by flag), areas.gd (built, variant), hands.gd (armlet, empty chest), flow.gd (flow_crypt), robot.gd (kill:n, slash, throw).  The finished shrines were NOT run again.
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
- The trap door in 667 opens with 20.0 (RoomGfxSwapFlags $004FEA entry 667); 638's passage by the fountain with 14.1; 93's ladder with 40.2; 44 with 32.7; 91 with 12.2.
- `CustomRoomActions1 $019B62` 647: 21.0..21.7 all set -> 22.3; Player_X < $21: sprites 2 3 away (20.6 not set) or sprite 1 away (20.6 set); else sprites 0 1 away.
- Behaviour command $2A MoveRandomTime has TWO numbers (least, most): `EB_MoveRandomTime`; the reader took one, corrected in tools/dungeon_room.py.  SetTarget = x word, y word in map units + 192.
- CSA_0079..0081, 00CC, 00E6 = what a tablet starts; CSA_007B puts the bowls out (tile swaps); CSA_00E8 moves the hit box of the mummy (651) by 64 units to the east of what is seen; CSA_00E7 fire ball = one heart.
- Recorded ways (InputPlayback $01086A): 33 east 20; 34 north 8, jump, west 33; 38, 39 south 9; 42 west 9.
- The armlet lies in the bag as "armlet"; Mir Tower takes it (CSA_0087).
- Damage of a thrown thing: taken as one stroke of the sword (not looked up).

## The way of the story here
20.0 night over -> trap door 667 -> crypt -> armlet -> Mir Tower -> 23.7 back; throne room 53: the duke drops him (19.0) -> 40 -> .. 81 Kayla (19.1) .. 72 (32.0) -> 90 (32.1) -> 104 (32.2) -> 105 (32.3) -> 107 -> 108 Zak and Lara (32.4) -> 109 -> 110 -> 35 Zak flies off with her (32.5) -> jump -> 34 -> 32 / 33.  From 32.5 on the castle is empty / occupied (rooms 54 58 62 64 66 69 75 79 84 87 89 95 99 102), 84: Arthur (32.6) -> 93: slash the armour (40.3 -> 40.2 ladder) -> 106 key -> 638 / 639 -> 640 switch (14.1) -> passage to Greenmaze by the fountain.
All rooms on the way are built since 2026-12-24 night.  RoomFall $A1A8: 53 -> 40 -> 80 -> 91, 81 -> 92, 49 -> 82, 106 -> 93; RoomClimb $A35A: 92 -> 81, 82 -> 49, 93 -> 106 (boards 113, ladder).  40: the gate stays open for 750 passes, in the remake a quarter longer (user OK 2026-12-24).  44's door to 45 is a secret one (32.7), 91's bars open with 12.2.
