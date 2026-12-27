# What the remake still lacks (audit of 2026-12-27 against the ROM, all found gaps worked off the same day)

Compared: all 816 rooms, the flags of all programs, 298 scenes, the scenes that start by talking (custom actions of the character scripts), 2098 lines.

## Built on 2026-12-27
| what | where | code |
|---|---|---|
| Fahl's fifty monsters (20 golds, one hit and it is over, 25 / 50 / 100 / 200 / 400 golds for stopping, Pawn Ticket for all) | 676 | areas/duel.gd, klein_house.gd `_fahl`, tools/duel_room.py; test aid LANDSTALKER_GODOT_DUEL |
| Greenpea's ball game, roulette, race, chicken toss, the jars of the old woman | 672 664 665 666 694 709 | games.gd |
| Friday and the villager in the corner of Massan (24.0; the USER missed it) | 592 | mercator.gd scene 16 |
| Purin in the street (5.2); at home in 680 she only comes with 5.5 and says something else | 633 | mercator.gd scene 47 |
| Who borrows 100 golds (20.4 26.2) | 631 | mercator.gd 106 107 108 |
| Dexter and the skeleton (20.3), the drink out of the floor (41.2) | 681 704 | games.gd |
| The blue ribbon (22.0 22.1), good for nothing as in the original | 32 | mercator.gd, recipes/blue_ribbon.py |
| Confusion, curse, paralysis: black mushrooms (56), cures at the priest and by items, rings | everywhere | place.gd ILL, route.gd `_bad_luck`, shop.gd BOOK_HEALS |
| Second pier | 544 | tools/dock_room.py |
| Ludwig's story, the mayor's second question, second lines of Friday's sisters | 668 85 622 462 | acts.gd, klein_house.gd, verla.gd |

## Not missing, only looked like it
498 (a piece of the river, the raft goes straight to 426), 524 (our 523 has the shrine and the lava already), 494 496 and the other numbers = versions of built rooms, 139 .. 141 143 (the intro has its own scene), 260 261 (lifts go through).

## Open
- Chests: all of the ROM that can be reached are there (counted 2026-12-27 against `dungeon_room.things`; 37 38 in 185 lie outside the map). 177 (592, on the stone bear) and 191 (666, passage behind the wall) were the last.
- Lines whose place is not settled: 0082 00BB 00EF .. 00F8 050D 0552 059E 059F 07A2 0858 .. 085D (scene texts nobody was found to call; may be unused).
- Scenes were compared by name and by robot in part, not all played one by one.  LESSON: "nobody calls it" must be checked for EVERY room of the speaker (Purin: 633, not only 680), and scenes that start by talking are not in the programs of the rooms.
