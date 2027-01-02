# King Nole's Labyrinth, rooms 355..423: facts for the remake

Collected 2026-12-27 (read only: ROM + disassembly + repo). Source tags: [ROM] read from the ROM tables, [DIS] disassembly, [REPO] remake code, (inf.) = my inference, NOT verified. Flag numbers are "byte.bit" in DECIMAL byte (as `dungeon_room.py` prints them; hex byte in brackets where FLAGS.md names it); script flags written `$1C.0` are hex bytes.
All 69 rooms 355..423 exist (no holes in the numbering, ROOMS.md has a name for each); all are connected to each other (BFS over doors + falls). No room variants by flag ($00A3D8 has no entry for them) and no climb entries ($00A35A) in the range. Rooms change only through entity programs (tile swaps, hidden / shown things).

**LOOK (user 2026-12-27: 'wichtig fuers labyrinth: die markanten farben. hoehlenaesthetik fuer diesen dungeon'):** the striking colours of the original (blue-teal walls with violet stones, bright green mossy floor, hot red shaft 399 .. 404) and a cave round the rooms (own look in tools/cavern.py).

## 1. The way through

Connections [ROM $11CEA2, roomgraph.py]; no door is "initially closed" (bit 0x01) in the range: all shutting is done by entities (gates, locked doors, blocks).
- ENTRY: Kazalt 738 <-> 355 (cells 14,24 / 19,17) [ROM]. 362 "exterior" is NOT an entrance: it is a forest clearing reached from inside (361 <-> 362 stairs) with a hole that falls back to 361; its only door is 361. (How Kazalt 738 gets to 355 is the lead's side.)
- EXITS: (a) 422 <-> palace 122 (stairs 18,25 / 39,54) = the "ice path to the palace" leads here via 388 -> 393 -> 416 -> 417 -> 422; (b) 404, 410, 422 each have two door cells to Kazalt cave 172 (lead's area); (c) 421 <-> 114 PILLAR_HALLWAY_TO_NOLE (57,62 / 17,19): Nole's stairway hangs off the palace, not off the labyrinth.
- Falls [ROM $00A1A8, fall lands in the room below; landing cell = same x,y (inf.)]: 362->361, 361->363, 367->368, 370->381, 371->406, 373->374, 399->400->401->402->403 (also door records with extra bits 8 between them), 406->407->408 (river), 409->410, 418->419->420->418 (loop).
- Order (inf., from graph + gating):
  1. 355 -> 356 -> {357 / 358 / 359 / 360 gate and spike rooms; 357 -> 361 -> 362 key chest (Key #108)} -> 364 (3 orcs + 3 spectres; locked door at its south end) -> 366 -> 367 hub.
  2. 367 hub: branches 368 (dark, via pit), 369, 372 -> 413 -> 423 -> 418 eye rooms, 373 -> 374 (Iron Boots), 375 -> 382 / 383 -> 384 -> 387 (LANTERN), 376 -> 370 / 371 / 405, 379.
  3. 377 / 382 -> 385 (ladder room, switches A and B) -> 388 ice path -> {390 (Key chest, locked door, -> 414 -> 415 tree logs, -> 391 hub), 393 spiral}.
  4. 391 hub (dark): 392 save room, 397 loop, 398 -> 399..403 shaft -> 404 Ifrit (Gola's Nail); 398 -> 412 -> 419.
  5. River: pit of 371 (or door 371 <-> 406) -> 406 (place raft 1 with Logs) -> 407 -> 408 -> 409 (place raft 2) -> 410 Spinner (Gola's Fang); 411 joins 406 and 410 by a plain door.
  6. 388 -> 393 spiral (door 58,23) -> 416 (dark, locked door) -> 417 Miro (Gola's Horn) -> 422 -> palace 122 / cave 172.
  7. With Nail + Horn + Fang in the bag, go (via palace) to 114 -> 421: the three items shine, stairs to Nole open (trigger TA_86 = condition 134, see section 3).
- Keys: 4 Key chests (362, 390, 396, 411) vs 4 locked doors (364, 376, 390, 416); the hide-flags of the doors are 9.1 (364), 9.6 (376), 9.5 (390), 9.4 (416) [ROM entity rules]. Which key opens which door is free (keys are generic, the game consumes any) (inf.).
- Raft: Logs (item 47) are cut in 415; ItemUseLogs $008A4A works only in 406 at RAM cell x44-45 y46-47 (sets 43.0) and in 409 at RAM cell x20-21 y17-18 (sets 43.1); a log is consumed each time [DIS].
- 12 DARK rooms (lit by the Lantern, chest in 387): 368 381 383 376 389 397 398 391 416 417 374 379 with bits 62.0..62.7 / 63.0..63.3 [ROM LightableRooms $008800, CheckIfRoomIsLit $0087BE, lit palette LabrynthLitPal $002DB4]. They are exactly the rooms with palette 40.

## 2. Table of rooms

cells = height map width x height of the room [ROM]. look: "lit stone" = tileset 16 palette 39 (mossy green floor, dark blue-teal cut-stone walls, drawn pictures checked: 355 357 362 364 367 368 371 385 388 392 393 404 406 408 418 421); ts48 = other brick set (379..386, 418..421); DARK = palette 40 (almost black until the Lantern is used); "hot red" = palette 41 (399..404, lava in 404); forest = 362 (tileset 17 palette 33: pines, dirt path, pond); teal = 418..421. Enemies = type, count; the stats of the original (health, attack?, gold?) are at the end of section 5. hazards = rolling / bobbing balls and spikeballs (not counted as enemies). "Door N" = connection record to room N. Chest numbers (#) are the ROM chest ids 108..133 (26 chests). Ground items = entity types $C0+item id (rule inferred from two checks: type $C0 = EkeEke in the shaft rooms, type $EF = Logs item 47 in 415). 
Floor types seen [DIS ProcessFloorType]: 7 pit, 8 warp pad, $0B/$0C ladders, 14 counter, 16 spikes, 40 (hex $28) Nole staircase, 38/39 locked door, 41 lava, 42..45 ice (NE SE SW NW slide), 46 goddess statue (all decimal).

| room | cells | look | enemies | chests / items | puzzle, doors, flags, falls |
|---|---|---|---|---|---|
| 355 | 19x33 | lit stone | 3x slime_purple, 3x slime_green | - | ENTRANCE from Kazalt 738 (door 19,17 <-> 14,24). Round switch hidden until all slimes dead; stepping on it sets room bit 1.0 (scratch) and opens the south gate (inf.). Exits 356, 378. |
| 356 | 32x16 | lit stone | - ; hazards: 2x spikeball S, 1x spikeball L | - | Hall of rolling spikeballs; crate. Exits 355, 357, 359, 364. |
| 357 | 37x26 | lit stone | - ; hazards: 4x spikeball S | - | 114 spike cells (floor type $10) + 4 small spikeballs on them (Iron Boots make spikes harmless). Round switch -> flag 50.3 (stays down) -> big concrete block drops (step). Doors 356, 358 x2, 359, 360, 361 (stairs). |
| 358 | 11x22 | lit stone | - | - | Round switch -> 50.2 (stays down) removes the golem statue that blocks the way. Doors 357 x2, 359, 360. |
| 359 | 47x14 | lit stone | - ; hazards: 3x spikeball L | - | One large spikeball sweeps; yellow platform hidden until room clear. Doors 356, 357, 358, 363 (dead end with Gaia Sword). |
| 360 | 14x16 | lit stone | - | - | Empty stair connector between 357 and 358. |
| 361 | 24x16 | lit stone | - ; hazards: 4x spikeball L | - | Jump puzzle: three wooden platforms (z48/72/48), four large spikeballs bobbing above; pit -> 363. Doors 357, 362 (stairs). FALL->363. |
| 362 | 27x19 | forest ts17 | - ; hazards: 4x sacred tree | Key(#108) | FOREST CLEARING ("exterior", tileset 17): ring of pines, dirt path, a hole in the middle (2x2 cells, falls to 361), pond, key chest. Four sacred trees (1 HP) by the hole; two small platforms hidden until "room clear" (inf.: cut the trees -> bridge over the pond). Only door: 361. FALL->361. |
| 363 | 20x15 | lit stone | - | floor: Gaia Sword | Dead end under 361 / 359: Gaia Sword lies on the floor (ground item type $C4 = item 4, inferred rule type-$C0 = item). Door 359. |
| 364 | 19x33 | lit stone | 3x orc_light_red, 3x spectre_purple | - | 3 orcs + 3 spectres. Locked door (needs a Key; hides when 9.1 set) at the south end; doors 356, 366, 378, 380. |
| 365 | 19x26 | lit stone | 3x skeleton_green ; hazards: 1x golem statue | - | 3 skeletons; invisible cube sets 50.5 when room is cleared -> two yellow platforms sink 32 (stairs). Golem statue decor. Doors 380, 383. |
| 366 | 22x32 | lit stone | 2x skeleton_green | Ekeeke(#109), Lifestock(#110) | 2 skeletons; two chests. Doors 364, 367 x2, 379. |
| 367 | 52x44 | lit stone | - ; hazards: 4x spikeball S | Lifestock(#111) | HUB 52x44: ~207 pit cells make a maze of narrow ledges; goddess statue ($2E floor cell (32,12)); warp pad pair (cells 18,21 <-> 28,36; door record joins them); round switch -> 50.4 starts the big wooden platform (ferry); 2 gates (hidden until clear); 3 small + 1 large spikeball; pit -> 368. Doors 366 x2, 368, 369 x2, 372, 373 x2, 375, 376, 379. FALL->368. |
| 368 | 15x39 | DARK | - ; hazards: 3x spikeball L | - | DARK. Round switch at the far end sets 1.0 -> north gate opens; 3 large spikeballs near the switch; crates. Door 367. |
| 369 | 16x20 | lit stone | - ; hazards: 1x spikeball S | - | 79 spike cells + one spikeball; vase. Doors 367 x2. |
| 370 | 29x24 | lit stone | - ; hazards: 1x spikeball S, 1x spikeball L | - | Ice strip (4 cells type $2A); square switch makes two platforms appear for 150 ticks (timed); small + large spikeball; pit -> 381. Doors 376, 377, 381. FALL->381. |
| 371 | 43x27 | lit stone | - | - | Three ice strips (13 cells $2A/$2B); no things; pit -> 406 (start of the river). Doors 376, 406. FALL->406. |
| 372 | 21x19 | lit stone | 3x knight_gold | - | 3 gold knights (only hurt when not blocking); gate opens when cleared. Doors 367, 413. |
| 373 | 33x21 | lit stone | 1x lizard_blue | - | Round switch (timed 30) lowers two platforms (ferry up/down); gate hides when cleared; vase; pit -> 374. Doors 367 x2, 374. FALL->374. |
| 374 | 31x21 | DARK | 3x ninja_purple | floor: Iron Boots | DARK; the room under 373: Iron Boots on the floor, 3 ninjas; two inert white skeletons. Door 373. |
| 375 | 23x17 | lit stone | 1x knight_gold | - | Square switch -> 1.0 opens two gates; gold knight. Doors 367, 382, 383. |
| 376 | 41x22 | DARK | - ; hazards: 2x gray ball, 2x spikeball L | - | DARK. Rolling balls and two large spikeballs on the ledges; locked door (Key, 9.6) at (640,144). Doors 367, 370, 371, 405 x2. |
| 377 | 21x19 | lit stone | 3x slime_green ; hazards: 1x spikeball L | - | 3 slimes; round switch appears when cleared -> gate. Spikeball high above. Doors 370, 385. |
| 378 | 21x19 | lit stone | 3x slime_green, 2x lizard_red | - | 3 slimes up at z240 + 2 lizards; two gates open when cleared. Doors 355, 364. |
| 379 | 21x19 | DARK ts48 | 2x ninja_purple, 2x spectre_purple | - | DARK, tileset 48. 2 ninjas + 2 spectres; two yellow platforms rise 48 when cleared; gate. Doors 366, 367. |
| 380 | 21x19 | lit stone ts48 | - ; hazards: 2x spikeball L, 2x spikeball S | Gaia Statue(#112) | Square switch (timed) with spikeballs; chest. Doors 364, 365. |
| 381 | 27x23 | DARK ts48 | 3x ghost_blue ; hazards: 1x ghost spawner | - | DARK. 3 blue ghosts + a ghost spawner (15 HP): ghosts respawn until the spawner dies (cf. CheckRespawnGhost); north gate opens when cleared. Door 370. |
| 382 | 40x29 | lit stone ts48 | - ; hazards: 2x spikeball L, 3x spikeball S, 1x gray ball | - | Moving wooden platform (up/down every 20 ticks), 5 spikeballs incl. one hidden (appears later). Doors 375, 385. |
| 383 | 35x20 | DARK ts48 | 2x mimic_blue | Ekeeke(#113), Ekeeke(#114), Restoration(#115) | DARK. Three chests plus 2 blue mimics (type 46, look like chests; inf.) standing apart. Doors 375, 365, 384. |
| 384 | 52x17 | lit stone ts48 | - ; hazards: 3x spikeball S | - | Round switch toggles two crates (stepping stones z128 / z16, hidden when off); 3 spikeballs high up; ladder cells. Doors 383, 387. |
| 385 | 52x46 | lit stone ts48 | 4x skeleton_green ; hazards: 1x golem statue | Lifestock(#116) | 52x46. Round switch A (136,472) -> 14.3 (block drops in 388). Switch B (512,192) appears when cleared -> 14.4 (removes block in 390). Golem statue vanishes when cleared. 3 skeletons. Ladders (type $0B/$0C). Doors 377, 382, 386, 388. |
| 386 | 19x19 | lit stone ts48 | 3x unicorn_green, 2x skeleton_green | - | 3 unicorn troopers (enemies, they say nothing) + 2 skeletons; switch hidden until clear -> north gate; two platforms rise. Doors 385, 395. |
| 387 | 47x21 | lit stone | 1x skeleton_green, 4x mummy_red | Ekeeke(#117), Lantern(#118) | 4 red mummies + skeleton; LANTERN chest; invisible cube fires scene 58 (Friday) once the Lantern is in the bag, sets 41.6. Doors 384, 389. |
| 388 | 36x37 | lit stone | 3x lizard_blue | - | ICE PATH (name ICE_PATH_TO_KN_PALACE): a big pale-blue ice lake drawn; only 4 cells flagged ice ($2A) at (18,12..15). 3 blue lizards; concrete block drops when 14.3 set (bridge); gate. Doors 385, 390, 393. |
| 389 | 24x23 | DARK | - ; hazards: 7x spikeball S | - | DARK. 7 spikeballs on 4 columns (z96..192) - a gauntlet. Doors 387, 390. |
| 390 | 26x41 | lit stone | - ; hazards: 2x spikeball S | Key(#119) | Round switch (timed 240) shows two wooden platforms over spikeballs; Key chest; locked door (Key, 9.5) at (368,640); concrete block hides when 14.4. 7 ice cells $2C. Doors 388, 389, 391, 414. |
| 391 | 20x51 | DARK | 3x lizard_blue | - | DARK, 20x51. 3 blue lizards; three round switches (revealed by kill order, set 52.0 / 52.1 / 52.2) each hides a pair of platforms at the south end / far north (switch puzzle). Doors 390, 392, 397 x2, 398 x2. |
| 392 | 52x52 | lit stone | 2x skeleton_green | Ekeeke(#120), floor: Record Book | SAVE ROOM: a long narrow-ledge maze (52x52). Skeleton priest (talk) at far east end beside a counter cell ($0E); Record Book appears on a platform after a chain of three hidden square switches (1.0 -> 1.1 -> 1.2 -> 51.0). 2 skeletons; Ekeeke chest. Door 391. |
| 393 | 49x48 | lit stone | 3x skeleton_green ; hazards: 3x spikeball S | - | SPIRAL ROOM 49x48 (height 194): spiral of ledges; big wooden platform patrols; two thin dark platforms fall when stepped on; 3 skeletons; 3 spikeballs far above; two yellow platforms hidden until clear (stairs). Doors 388, 394 x2, 416. |
| 394 | 20x8 | lit stone | - | - | Short connector, two doors both to 393 (a loop to cross the spiral).  |
| 395 | 20x22 | lit stone | 3x skeleton_green | - | 3 skeletons; timed round switch -> north gate + south gate; crate appears when cleared. Doors 386, 396. |
| 396 | 21x39 | lit stone | - | Key(#121) | Two sliding yellow platforms carry him over a gap; square switch (timed) shows the Key chest while pressed (inf.). Door 395. |
| 397 | 16x41 | DARK | - | - | DARK. Two invisible cubes = floor plate; stepping sets 1.0 and a concrete block appears. Doors 391 x2 (loop). |
| 398 | 16x43 | DARK | 4x lizard_blue | - | DARK. 4 blue lizards; concrete block (208,512) hides when 56.5 (Ifrit dead). Doors 391 x2, 399, 412. |
| 399 | 26x21 | hot red | - | floor: Venus Stone | Shaft chain 399 -> 400 -> 401 -> 402 -> 403: each room has pit(s) down AND a door record (extra bits 8) to the next, so the way back up exists (inf.: ladder / stair). Venus Stone on the floor here. Door 398. FALL->400. |
| 400 | 26x21 | hot red | - | floor: EkeEke | Shaft; EkeEke on floor.  FALL->401. |
| 401 | 26x21 | hot red | - | Ekeeke(#122) | Shaft; chest. FALL->402. |
| 402 | 26x21 | hot red | - | Dahl(#123) | Shaft; chest with Dahl. FALL->403. |
| 403 | 26x27 | hot red | - | - | Bottom of the shaft; empty; door 404 (29,38). |
| 404 | 27x37 | hot red | 1x firedemon | Gola Nail(#124) | FIRE DEMON boss (Ifrit), lava all round (52 cells $29), red pressure plates in a cross; warp pad island at the SW; chest appears when it dies (tile swap, sets 56.5). Doors 403, 172 x2 (Kazalt cave). |
| 405 | 34x28 | lit stone | - ; hazards: 3x spikeball S | Lifestock(#125) | Four timed square switches: all four lit (cond 95 = bits 1.0..1.3) -> Life Stock chest appears, 3 hidden spikeballs. Doors 376 x2. |
| 406 | 46x46 | lit stone | - | - | RIVER start: old dwarf NPC (talk, sets 28.0), 1st RAFT: use Logs at RAM cell x44-45 y46-47 (ItemUseLogs $008A4A) -> sets 43.0, raft appears (tile swap) and carries him on after he steps on it (cond 121). Warp pad. Doors 371, 411; pit -> 407. FALL->407. |
| 407 | 44x50 | lit stone | - | - | River drop: raft runs scripted path (scene 59). No doors. Pit -> 408. FALL->408. |
| 408 | 44x52 | lit stone | - | Ekeeke(#126) | River landing on a small island; second raft entity (sets 43.2); Ekeeke chest. Door 409. Water look. |
| 409 | 20x33 | lit stone | - | Ekeeke(#127), Gaia Statue(#128) | 2nd RAFT place: use Logs at RAM cell x20-21 y17-18 -> sets 43.1 (SECOND_RAFT_PLACED_IN_KNL); raft appears, carries him on (cond 122); chests; pit -> 410. Door 408. FALL->410. |
| 410 | 43x39 | lit stone | 1x spinner_white | Gola Fang(#129) | SPINNER boss (white, 210 HP); on arrival cube sets 43.3 and scene 61 (Friday); chest Gola's Fang appears when Spinner is low/dead (sets 56.0). Doors 411, 172 x2. |
| 411 | 13x32 | lit stone | - | Key(#130), floor: Hyper Breast | Hyper Breast on floor, Key chest, warp pad. Doors 406, 410. |
| 412 | 11x29 | lit stone | - | - | Empty connector 398 <-> 419 (door 419 (40,27)). |
| 413 | 11x27 | lit stone | - ; hazards: 4x spikeball S | - | Four square switches (all four = cond 95): platforms + gate vanish; 4 spikeballs (2 high, 2 low). Doors 372, 423. |
| 414 | 12x16 | lit stone | - | - | Cave-logs entrance: the dwarf's son (talk; flags 28.1, 41.4). Doors 390, 415 (two stairs). |
| 415 | 43x9 | lit stone | - ; hazards: 1x sacred tree | floor: Logs (item 47), floor: Logs (item 47) | TREE LOGS: one sacred tree (1 HP) at the top; cut it -> two Logs items appear (sets 41.5); dwarf runs a scene. Door 414. |
| 416 | 18x36 | DARK | 2x lizard_blue ; hazards: 4x spikeball L | Garlic(#131) | DARK. 2 blue lizards, 4 large spikeballs; locked door (Key, 9.4); Garlic chest appears when cleared. Doors 393, 417. |
| 417 | 23x31 | DARK | 1x miro_2 | Gola Horn(#132) | DARK. MIRO boss (220 HP, talk first); two wooden platforms vanish when 56.2 set; chest Gola's Horn. Doors 416, 422. |
| 418 | 40x35 | teal ts48 | - | floor: Spike Boots (item 8) | EYE ROOM (tileset 48, 40x35, dark teal): Spike Boots on floor; three rooms 418 -> 419 -> 420 -> 418 loop by pits; exits only 418 -> 423 and 419 -> 412. FALL->419. |
| 419 | 40x35 | teal ts48 | - | Lifestock(#133) | Eye room 2: Life Stock chest; pit -> 420; door 412 (40,27). FALL->420. |
| 420 | 40x35 | teal ts48 | - | - | Eye room 3: empty; pit -> 418 (loop). FALL->418. |
| 421 | 48x52 | teal ts48 | - | - | STAIRWAY TO NOLE (3 long staircases, floor type $28, loop). Entered from palace 114; three Gola items in the bag at the foot (X<$19, Y=$16) -> scene 76 (items shine), three flashes, tile swap opens the stairs. Door 114. |
| 422 | 50x18 | lit stone | - | - | Connector to Kazalt cave 172 (x2), the palace 122 (stairs) and 417; warp pad. Doors 172, 417, 122. |
| 423 | 11x29 | lit stone | - | - | Connector 413 <-> 418. |
## 3. Story: flags, scenes, people, bosses

Flags set / read in the labyrinth (byte.bit, decimal byte):
| flag | meaning | set by | read by |
|---|---|---|---|
| 1.0..1.3 | scratch bits of the room (switch states; byte 1 low nibble, cond 95 = all four set) | switches of the room | gates / platforms / chests of the room. Reset on leaving the room (inf., not verified) |
| 9.1 / 9.6 / 9.5 / 9.4 | locked door opened (364 / 376 / 390 / 416) | Key used on the door (CheckUnlockDoor $01A4A4 / UnlockDoor $01A4BC) | door entity hides |
| 14.3 | block in 388 drops | round switch A (136,472) in 385 | 388 block |
| 14.4 | block in 390 gone | round switch B (512,192) in 385 (appears when room cleared) | 390 block |
| 28.0 ($1C.0) | old dwarf (406) spoke: you need a raft, find my son, get Logs | his dialogue (char script CS_0142) | son (414) |
| 28.1 ($1C.1) | son's line: go up and cut the tree | XS_012B at the son (only if 28.0) | - |
| 41.2 / 41.3 / 41.4 ($29.2..4) | answers of yes/no questions of the dwarves (CSA_012B sets 41.2; CSA_0137 41.3; CSA_0138 41.4) | dialogue | 414 gnome moves when 41.4 set (custom room action "Cave logs entrance" $019E = 414) |
| 41.5 ($29.5) | Logs taken | 415 (tree cut, 2 Logs, ShopItem 0) | dwarf 406 text, trigger TA_77 (cond 119) |
| 41.6 ($29.6 FRIDAY_TALKED_AFTER_GETTING_LANTERN) | Friday's line after the Lantern | invisible cube in 387, scene CSA_013A | itself |
| 43.0 ($2B.0) | first raft placed (406) | ItemUseLogs | raft of 406 |
| 43.1 ($2B.1 SECOND_RAFT_PLACED_IN_KNL) | second raft placed (409) | ItemUseLogs | raft of 409, TA_77 |
| 43.2 / 43.3 | raft ride started (408) / arrived at 410 (cube; the dwarf says "take care" when 43.3) | entities | CS_0142_1 |
| 43.7 ($2B.7 SAW_DUKE_TAUNTING_IN_SHELL_BREAST_ROOM) | Duke taunts (inf.: scene text 0x133 'am I going slow enough, hurry' is probably the Duke; unverified) | not found in rooms 355..423 | FRIDAY_HINTS only; where it is set: UNKNOWN |
| 50.2 / 50.3 / 50.4 / 50.5 | permanent puzzle bits: 358 / 357 / 367 / 365 | switch in the room (stays down) | block / statue / ferry / platforms |
| 51.0 | record-book platform falls | last of three switches in 392 | 392 platform |
| 52.0 / 52.1 / 52.2 | three switches of 391 | 391 | 391 (hide-rules) |
| 56.5 / 56.0 / 56.2 | Ifrit (404) / Spinner (410) / Miro (417) beaten | their chest programs, boss AI | the boss entity hides when set; 398 block hides on 56.5; 417 platforms on 56.2 |
| 62.0..63.3 | dark room lit (list above) | Lantern used in the room | CheckIfRoomIsLit at room load |

Scenes (HiCutscene n = CSA_01xx with xx = n in hex, text numbers from the cutscene table):
- 387: CSA_013A (cut 58): Friday says they can go back to the dark room now (after Lantern).
- 406: CSA_013C (cut 60, raft start): Friday "wow, this is wild, where are we going?"; 407 / 408: CSA_013B (cut 59) starts the ride (FallRate 16).
- 410 arrival: CSA_013D (cut 61): Friday "a little scary but fun"; Nigel answers (envy).
- 410 Spinner: intro by talk (text 0x134: "you shall never get the treasures, I'll use my Rock'n'Roll attack"), CSA_0144 (cut 68) frees Sprite 3; CSA_0145 (cut 69) on defeat: BGM restored, text 0x135 (apology to "my king"), Spinner hidden. Chest condition 125 = TA_7D: Sprite3 health below 100.
- 417 Miro: intro text 0x136 (remembers Mir's tower, no longer afraid of garlic), CSA_0146 (cut 70) frees Sprite 2; CSA_0148 (cut 72) on defeat: text 0x137 (same as me, I have no girl), Miro hidden; TileSwap 1, 2 and flag 56.2.
- 415: CSA_0139 (cut 57): dwarf scolds Nigel for cutting the tree when he did not need Logs (text 0x12C).
- 386: the unicorns say nothing. Text 0x130 (0835 .. 0838, scene 256 + 63) belongs to room 308 of the lake shrine and runs there (see.gd).
- 421: CSA_014C (cut 76, text 0x13F "the 3 items suddenly shone brightly") when TA_86 (cond 134) is true: Nail, Horn and Fang in the bag, standing at X < $19, Y = $16; then three DecayFlash entities and a tile swap open the staircase; Nole's voice text 0x140 at the top (outside range).
- People: gnome (dwarf father) 406; gnome son 414; gnome 415 (jumps down after the tree is cut); skeleton priest 392 (save room, 123, uses counter cell $0E; record-book trade is built in `godot/areas/mir.gd` for room 775 "dead priest" [REPO]); goddess statue 367 (type 100). 
- Bosses (all three are "Gola's guardians", text of char script: three monsters in the labyrinth are Gehenna's gatekeepers): Ifrit = firedemon 404 (100 HP, AI EnemyAI_Ifrit $1AE3C2, lava room), Spinner = spinner_white 410 (210 HP, EnemyAI_Spinner $1AE15C), Miro = miro_2 417 (220 HP, 50 gold, EnemyAI_Miro $1ABC34). After each falls a chest appears with Gola's Nail (404, #124) / Fang (410, #129) / Horn (417, #132) and the flag 56.5 / 56.0 / 56.2 is set. No boss in 355..423 beyond these three; Gola himself is not here (EnemyAI_Gola $1AEEFE belongs elsewhere; not verified where).

## 4. Special mechanics: do the finished areas have them? (grep in remake/godot/*.gd and areas/*.gd)

| mechanic | where in labyrinth | in repo? |
|---|---|---|
| doors from programs, switches (round / square), gates (103 / 104), crates, platforms, balls, spikeballs, falling floors, chests, key doors, pits, floor spikes | everywhere | YES: `dungeon.gd` (forms table 19 20 21 22 73 74 76 83 84 85 89 90 93 103 104 108, key_door, `_on_top`, floor type $10 spikes strength 256) and `acts.gd` (plays the original programs). Missing forms: 113 small wood platform, 114 thin dark platform, 119 golem statue 1, 17 vase, 81 invisible cube (logic only), 75 sacred tree, 132 gnome (model exists: castle_folk/Gnome.glb), 123 priest (model castle_folk/Skeleton_Priest.glb, used in mir.gd) |
| moving platforms with MoveUntilCollision / MoveDown... (382, 393, 396, 367 ferry) | 367 382 393 396 | partly: `acts.gd` has MoveUntilCollision, EnableGravity; thieves.gd special cases; the long ferry + falling thin platforms of 393 untested (inf.) |
| RAFT with Logs (item use at a marked cell, tile swap, scripted ride 406..410) | 406 407 408 409 410 | NO for the item use / ride. Raft model exists (`nole_things/Raft.glb`, dungeon.gd forms 53) and a raft ride in `areas/thieves_out.gd` + `thieves.gd` (Ryuma / cave 185); `acts.gd` mentions raft. No "Logs" item in menu.gd / hands.gd |
| TREE LOGS (sacred tree 1 HP cut -> two Logs items, 41.5) | 415 | NO (no code for type 75 / Logs; `ShopItem` only in shop.gd) |
| SPIRAL room 393 | 393 | no special mechanics beyond platforms; geometry only (inf.) |
| ICE floor (types 42..45, slide; Snow Spikes = Spike Boots item 8 stop it) | 371 388 390 (4..13 cells each) | NO (grep: no HandleIce / Snow Spikes anywhere) |
| SAVE room 392 (priest, record book) | 392 | partly: record-book trade in `areas/mir.gd` (GOODS "record"); the three-switch chain and falling platform come from acts.gd programs (inf.); priest model exists |
| DARK rooms lit by Lantern (12 rooms, bits 62/63) | see list | NO for the item / dark look. `lamp.gd` has "Lantern" lamp glow props only; no Lantern item, no per-room lit flag |
| LAVA (type 41) harm, Fireproof Boots | 404 | YES in `areas/mine.gd` (5 hearts, boots exempt), `menu.gd` has Fireproof Boots; boot item "Iron Boots" (spikes) and "Snow Spikes" not found in menu.gd / hands.gd |
| WARP PADS (type 8, pairs inside a room 367, pads in 404 406 410 411 422) | 367 404 406 410 411 422 | YES for Mir tower pads (`areas/mir.gd`) and tree warps (`tibor.gd`); not checked that it handles two pads inside ONE room (367) |
| GOLDEN / hidden chests that appear when cleared / lowered by switches, ground items (type $C0+) | many | chests YES (chest.gd, hands.gd CONTENT); ground items yes in other areas (klein.gd LIES_MORE) |
| Falls through pits to the room below (+ loops 418-419-420) | many | YES `dungeon.gd` (`fall`, `to_fall`) for shrines; loop of three rooms new (inf.) |
| Door records with extra bits 8 (399..403 chain, 400 <-> 399 ...) | 399..403 | unknown meaning, no repo code |
| Boss fights Ifrit / Spinner / Miro with intro talk + chest after | 404 410 417 | NO: no code for types 157 159 160 (grep); Quake / Duke bosses exist in brunnen.gd / see.gd as models of how to do it |
| Ghost spawner (type 144) | 381 | related: Bone_Heap + CheckRespawnGhost in `areas/tibor.gd`, `out_ost.gd`, `mine.gd` (type 143); type 144 not mapped |
| Final stair of Nole: tile swap + flashes (421) | 421 | partly: `castle.gd` has TileSwap; 3-flight staircase loop (HandleNoleStaircase $006482, camera re-base) not found in remake |

## 5. Enemies: models and code

Model = `~/.landstalker_remake/assets/game/near/monsters/*.glb` (or orc/, slime/); code = fighters mapping / behaviour table in godot (route.gd table or area gd) [REPO].
| type | name (count in 355..423) | model | fighting code |
|---|---|---|---|
| 6 | orc_light_red (3) | Orc_light_red | YES (orcs.gd) |
| 130 / 131 | slime green (9) / purple (3) | Slime.glb (dressed) | YES (slime.gd, see.gd maps 130, 131) |
| 43 | skeleton_green (20) | Skeleton_Green | MISSING: not in any fighters map or table (41 white, 42 violet exist) |
| 151 | spectre_purple (5) | Spectre_Purple | MISSING for this type (149 / 150 have table rows + Minds Vanish) |
| 31 | knight_gold (4) | Knight_Gold | YES (route.gd row 31, Minds Block) |
| 28 | lizard_blue (13) | Lizard_Blue | PARTLY: klein.gd maps the model, no table row for 28 (27 red has) |
| 27 | lizard_red (2) | Lizard_Red | YES |
| 25 | ninja_purple (5) | Ninja_Violet | MISSING row (23 black, 24 red exist) |
| 46 | mimic_blue (2) | Mimic_Blue | MISSING row (44 black, 45 brown; Minds Pounce exists) |
| 37 | mummy_red (4) | Mummy_Red | MISSING row (35 white, 36 green; Minds Unwind / Grab exist) |
| 34 | ghost_blue (3) | Ghost_Blue | YES (brunnen.gd row 34) |
| 144 | ghost_spawner_gray (1) | Bone_Heap(.glb, _Green, _Violet) probably | NO mapping (143 exists) |
| 40 | unicorn_green (3) | Unicorn_Green | YES (see.gd row 40, Minds Guard Dodge) |
| 139 | golem_statue_2: 365 and 385 (i 2) are ENEMIES with one heart, not decor; 385 i 8 blocks the way until all are beaten | Golem_Green | dungeon.gd BREAKS |
| 160 | firedemon / Ifrit BOSS (100 HP) | Fire_Demon | NO boss code |
| 157 | spinner_white BOSS (210 HP) | Spinner_White | NO boss code |
| 159 | miro_2 BOSS (220 HP) | NONE (no Miro model found) | NO |
| 73 / 74 / 19 | spikeballs S / L, gray ball | shrine_movers/Spike_Ball_*, Ball_* | YES (dungeon.gd; behaviours 74, 149, 226, 905, 910, 916 come from acts.gd programs) |
| 75 | sacred tree (hp 1) | trees/ (Forest_Tree; no "sacred" cut model) | NO |
Original stats [ROM STATS $01B6F0] (health, 2nd byte, gold? meaning of 2nd byte unverified): orc 8/6/6; ninja 26/8/7; lizard_red 7/6/6; lizard_blue 12/7/8; gold knight 9/7/9; ghost_blue 10/5/0; red mummy 10/7/9; unicorn 23/7/7; skeleton_green 9/6/8; mimic_blue 11/7/12; slime green 8/7/5, purple 7/9/6; spectre_purple 9/7/5; Ifrit 100/30/0; Spinner 210/30/0; Miro 220/30/50.

## 6. Proposed sections (4, 69 rooms, ~ 7.4k / 13.8k / 17.4k / 20.9k cells of floor-plan area)

| section | rooms | content | borders (doors) |
|---|---|---|---|
| A "Gate and first maze" (15) | 355 356 357 358 359 360 361 362 363 364 365 366 378 379 380 | entrance from Kazalt, spike / switch rooms, forest clearing 362 (own tileset), key chest, first locked door | 366 <-> 367 (x2), 379 <-> 367; 355 <-> 738 Kazalt |
| B "Hub 367 and the dark galleries" (17) | 367 368 369 370 371 372 373 374 375 376 377 381 382 383 384 387 405 | big pit-maze hub with warp pads, ice 371 / 370, Iron Boots, Lantern, dark rooms, pits to 368 381 374 | 372 <-> 413, 371 <-> 406 (+ pit 371 -> 406), 377 <-> 385, 382 <-> 385, 387 <-> 389, 366/379 <-> A |
| C "Ice path, spiral, save room, palace stair" (18) | 385 386 388 389 390 391 392 393 394 395 396 397 398 414 415 416 417 422 | switches A / B, ice lake, spiral 393, save room 392, tree logs 415, Miro 417, exit to palace 122 and cave 172 | 398 <-> 399 and 398 <-> 412, 417 / 422 outwards (122, 172), 387 <-> 389 |
| D "Shaft, river, eye rooms, Nole stair" (19) | 399 400 401 402 403 404 406 407 408 409 410 411 412 413 418 419 420 421 423 | Ifrit shaft (hot), raft river with two rafts and Spinner, eye loop with Spike Boots, Nole stairway | 404 / 410 doors to 172, 421 <-> 114, 413 <-> 372, 371 <-> 406, 412 <-> 398 |
Option for 5 sections: split D into D1 river (406 407 408 409 410 411, 6 rooms, needs 371 and 415's Logs) and D2 (399..404, 412 413 418..421 423, 13 rooms). Order of building by story: A, B, C (gives the tree logs), D river needs Logs from C, so D after C.
Cross-border gating to remember: 398 block (56.5), 390 block (14.4) / 388 block (14.3) are set in 385 (C) and read in C; Lantern (387, B) lights rooms in A / B / C (379 in A is dark!); Logs from 415 (C) used in 406 / 409 (D).

## 7. Uncertain / not verified

- Meaning of the "extra bits" 0x08 in door records 399..403, and of e=10 / 20 values (printed raw by roomgraph.py).
- Whether the ice cells are only the strips listed or the whole drawn lake of 388 (HM flags only 4 cells at (18,12..15)); same for 371, 390.
- Landing cell after a fall (assumed same x,y); behaviour of the self-linking door record in 367 (cells (30,33) <-> (40,48) = pad pair at HM (18,21) / (28,36): looks like two warp pads, type 8 at those cells, not run).
- Exact solutions of room puzzles (kill orders, timed switches 150 / 240 ticks); notes in the table are read from the entity programs, not played. Conditions: 1 = something stands on it (TA_01), 2 = room cleared (TA_02), 95 = all four scratch bits 1.0..1.3, 98 = TA_62 (enemy-alive test, details unread), 119 / 120 / 121 / 122 / 123 / 125 / 126 / 127 / 134 = TA_77 / 78 / 79 / 7A / 7B / 7D / 7E / 7F? / 86: read for 77, 78, 79, 7A, 7B, 7D, 7E, 86 only.
- Ground item rule (type = $C0 + item id) from two matches + names of rooms; Gaia Sword in 363, Iron Boots 374, Venus Stone 399, Hyper Breast 411, Spike Boots 418, Record Book 392 depend on it.
- Which key fits which locked door; whether keys vanish; where 43.7 (Duke taunt in the shell breast room) is set; where Friday's line CSA_013B text 0x13B (crazy maze / Kayla) is triggered.
- Mimic chests: that the two mimics in 383 are not among the three chests (they are separate entities; chests 113 114 115 are plain).
- 392: that the lying platform with entity 227 carries the Record Book (item 35) and what the priest does (talk=0 only).
- 355's gates: which opens on switch vs on clear (programs: two gates, one waits for flag 1.0, the other hides at 1.0 too).
- 381 ghost spawner stats (15 / 2 / 20) look like a spawner, not a fighter; real behaviour not read.
- Looks: dark rooms in their LIT palette were not rendered (only unlit pictures seen); the pictures I judged: 355 357 362 364 367 388 392 393 404 406 408 418 421 383 (383 unlit = black).
- Labyrinth room versions by flag: none found, but graphics-swap table $004FEA (RoomGfxSwapFlags) was not scanned for these rooms by me beyond dungeon_room's SWAP list (empty for 355..423).

## 8. Checked by the lead (2026-12-27)
- Recomputed from the ROM and the same: ways out (355 738; 404 410 422 -> 172; 422 -> 122; 421 -> 114), falls, no versions by flag, chest contents (keys 362 390 396 411, Nail 404, Fang 410, Horn 417), bosses 404 / 410 / 417 with 100 / 210 / 220 health.
- Not by doors alone: 407 408 409 (river, falls), 420 421.
- WRONG in section 4 / 5: Miro is not missing. His fight exists (godot/areas/mir.gd `_miro`, room 782); 417 needs it again with the values of type 159.
- Not checked: puzzles of the single rooms, order of the ways, ice, landing places.

## 9. State of building (2026-12-27)
- Built as a trial of the look, NOT live: 355 356 357 364 (reader labyrinth.py, stone lib/labyrinthkit.py, recipes/labyrinth_rooms.py + labyrinth_things.py, cavern.py looks "labyrinth" / "ember", areas/labyrinth.gd). Picture for the user: lktest/aussen/kazalt/AKTUELL_labyrinth.png.
- ROCK APPROVED by the user 2026-12-27 ("fels passt so. ganzes labyrinth umsetzen und kazalt").
- His corrections: fewer crystals, none set on the rock (violet = in the stone); straight pillars turned down; same broken rock on platforms and cave; no lanterns on stalagmites in ANY dungeon (torches hang on the arch now: marks.gd `_torches`; the bowls along the edges of the lake shrine, posts with a 4th number, still stand; other caves have to be looked at with it).
- Open: 357 the raised platform over the crossing (shut cells in the map) is not built; doors, puzzles, dark rooms, 362, all other rooms.

## 10. State (2026-12-27, second part)
- All rooms 355 .. 423 without 362 are built and start without an error (`skripte/start_alle.sh`); doors by robot (`skripte/tueren_lab.py`): 143 of 172 straight away; the others are shut on purpose (gates, statues, and platforms of type 21 / 113 that lie as a lid on a hatch until the room is solved: 379 386 391 413 417) or lead to rooms not built yet (738 362 172 122 114). THE PUZZLES THEMSELVES ARE NOT RUN by the robot yet.
- Items (labyrinth_items/, after the ROM pictures of tools/item_picture.py): Gaia Sword, Iron Boots, Spike Boots, Lantern, Logs, Venus Stone, Nail, Horn, Fang. In the menu, boots are seen on Nigel (shoes.gd).
- labyrinth.gd: ice, dark rooms + Lantern, logs laid down (43.0 / 43.1), conditions 119 .. 134. Missing: tree of 415 (type 75), raft rides 406 .. 410, bosses 404 410 417, gnomes' talk, scenes 57 .. 72, stairs of 421.

## 11. State (2026-12-27, third part): the labyrinth can be played
- Doors (`skripte/tueren_lab.py`, 172 ways): all pass except those shut on purpose; by robot also: 386 (switch -> gate, lids rise -> hatch), 379 (lids), 368, 391 (crate on the plate, three hatches), 390 (14.4 / key door), 358 (statue), 372 (gate), 413 (plates carried and piled under the balls + he stands on one: all four), 405 (plates pile; chest not run to the end), 392 (Record Book carried to the priest, game recorded), 362 (key chest; the stairs shut behind him, the way back is the hole under the four sacred trees), 414 / 415 / 406 (gnomes, tree, logs).
- Command MoveUpTimed / MoveDownTimed was unknown to acts.gd (only tibor.gd had it): labyrinth.gd `_command`. Plates of type 84 with the lift bit are carried; balls (19 73 74) press plates (`_ball_on`).
- Guardians: labyrinth.gd `_ifrit`, `_spinner`; Miro 417 = mir.gd `_miro` (type 159). The original does ONE step of the AI per picture (watched with `skripte/boss_spur.py`): Ifrit 21 passes a shot, 33 a triple, 31 melting, 40 a flight; Spinner curls 20, rolls 8 units a pass until something stops him, strikes 20. Here times 4 / 3. Ifrit is dead at 0, Spinner and Miro give up under 100 of 210 / 220 (conditions 125, 127). Models: labyrinth_things/Ifrit.glb = Codex' ifrit02 with our clips laid on ITS rest pose (`skripte/ifrit_clips.py`), Spinner = game/near/monsters.
- Rafts: `RAFTS`, `_update_ride`: 406 over the edge -> 407 down before the wall of water -> 408 beside the island (43.2); 409 into the whirl -> falls to 410 (43.3, scene 61). River cells = kind "b" (no floor, the lake of the cave: cavern.py WELL_LEVEL). LANDSTALKER_GODOT_RIDESHOT=n saves a picture every n passes of a ride.
- Warp plates: Pad_Labyrinth.glb, those of 404 406 410 only once 56.5 / 56.0 is set.
- Open: the raised roof on pillars over the crossing of 357 (nobody can get up there), stairs of 421 + scenes 76 / 77 (finale), one run through the whole labyrinth in one go.
- 405 proven by robot to the end (2026-12-27): each plate presses only the one below it, so all four go in ONE pile of four beside the stairs (28,23), the lowest 3; the last one is laid from the top step (height 96) and he steps onto it: 1.0 .. 1.3 all on, the chest appears and stays (Life Stock). While 0 / 1 / 2 are pressed a spiked ball lies on the bridge: bring all plates over first. A plate laid with its edge on the step hangs there and does not press.
- IFRIT'S FIRE (2027-01-02, 0a916): `godot/flames.gd`. Original, sprite graphic $08 (looked at, drawn from the ROM): animation 2 / 3 = back / front, pictures 0 1 arms, 2 arms up, 3 hangs like a mushroom over his pool, 4 a ball with his face, 5 falls together, 6 a heap of embers; animation 6 / 7 = the ball in flight. QueuedAction $0300 $0400 $0500 in the flight, $0600 $0700 when he melts. Here: `_balled` (0 himself, 1 the ball) and `sunk` (goes down 56 units, the lava hides him).
- 2027-01-02, 365 and 385: the platforms (50.5) and switch B with the golem in the way wait for ALL enemies, also for the statue on its island. A ball stands before it: whirlwind of the charged Ice Sword in a jump, or the Gaia effect. Until then the remake took it for scenery.
