# Area DESTEL (outdoors 2): state, facts, open points

Files: `rooms/out<N>.json` + `room<N>_cells.json`, `rooms/land_destel.json`, `godot/areas/out_destel.gd` (scenes, water of its own, platforms, "lying" things), `recipes/destel_things.py` (models, local `destel_things/`),
`recipes/destel_rooms.py` + `lib/destel_rooms_data.py` + `tools/furnish_destel.py` (insides, shells local `destel_rooms/`), people / lines / hide rules by `tools/story_rooms.py` (list DESTEL).

## State per room (P = proven by headless robot runs, B = built, not proven, - = not begun)
| rooms | state |
|---|---|
| 471 | - (belongs to the mines 236; 472 has the cave mouth to it, the exit is prepared) |
| 472 476 473 478 482 726 | P every border both ways, lift of 473, both lifts of 478, jump of 482, chests 473 482; looked at beside the ROM picture |
| 481 | P with 517 516 (478 <-> 517 <-> 516 <-> 481) |
| 727 .. 736, 516 517, 491 | P every door and way inside both ways; looked at beside the ROM picture |
| 483 488 489 490 525 | P every border both ways, chests of 490, both scenes of the duke; chest of 483 and the ring there: in work |
| 501 .. 505 514 508 509 515 541 542 545 523 526 527 | B |
| 522 | - (inside of the lava cave) |
| 492 487 486 485 484 518 148 | - (seeds read, scenes of Zak written in out_destel.gd, land not laid out) |
| 546 .. 555 | - |

## Flags and scenes
- 40.7 (28.7): 488, he steps on the end of the landing stage: the duke mocks him from his raft and sails; afterwards 488 is empty (hide rule 'this one and all after it': story_rooms.hidden()).
- 42.0 (2A.0): 525, he stands on top of the rock (z > 235): the five rafts land at the shrine, the duke and his men go in.  From then: thief of 730 and the men of 731 / 735 leave their rooms, two of them stand in 726; the boatman 491 is sold out; the lines of stage 28.
- 39.2 (27.2): Gaia Statue in the lava room 522 opens the bridge of lava in 523 ("late" cells, Lava_Bridge).  Sets: ItemUseGaiaStatue.
- 42.7 (2A.7): 486, Zak on the bridge (conditions 109).   39.0 (27.0): 492, the fight with Zak (condition 110).
- Item 13 (Mars Stone, a ring) lies on the terrace of 483: kept as journey.ring, worn at once (keeps poison away); Restoration (46) and Dahl are sold in 733 / 517 / 526.

## Local models (wait for the user's OK, not in remake/models)
destel_things/: House_Destel_A B C C2 D D2 E, Inn_Destel, Well_Destel, Stair_Posts, Bed_* (flower beds), Lake_Shrine, Lava_Bridge, Ledge_517, Plank_Bed, Hide_Grey, Straw_Seat, Restoration, Mars_Stone.   destel_rooms/: Room<N>_Floor / _WallN W S E of 14 rooms.

## Open points
- acts.gd _setup_story takes the hide rules with 'from here on all' (third value True) for one entity only: 52 85 98 454 644 have such rules too.
