# Area SEE: the Lake Shrine from inside, rooms 291 .. 354 (2026-12-26, session 21; branch agent/brunnen, folder lktest/aussen/brunnen)

Files: `lib/areas/see.py` (reader through ost.py), `recipes/areas/see.py` + `recipes/see_rooms.py` (stone of the waterfall shrine), `recipes/see_things.py` (Ice_Sword), `godot/areas/see.gd` (extends brunnen.gd), GROUPS in `tools/cavern.py`.
Assets: `see_rooms/`, `see_things/`, `cavern/dun291 ..`.  Build `skripte/bau_see.sh N ..` (own folder per build), pictures `bild_see.sh`, robot `scratch/sweg.sh`, all doors `skripte/alle_tueren.py`.

## Way
523 -> 308 (three unicorn troopers, 43.5) -> 302 -> 305 (dead priest, Record Book, warp plate to 334) / 306 / 307 -> 303 -> hatch 291 -> 301 -> 293 (43.6) 294 295 297 -> 324 .. ; 304 -> 299 -> 296 298; 300 / 292; 309 310 311 316 318 315; 312 313 314 326 325; 317 320 321 327 323;
334 -> 347 351 330 -> 350 -> 348 the duke -> Mir's room 784 (Axe Magic, stage 29) -> 475.   Pits lead into the room below (292 -> 310 -> 330, 296 -> 318, 312 -> 335, 316 -> 334, 320 -> 337, 322 -> 340, 325 -> 328, 293 -> 314, 295 -> 324).

## Flags
7.4 317, 7.5 306, 9.2 330, 9.3 341 key doors - 12.4 324, 12.5 350, 14.5 347, 16.6 343, 16.7 319 (bridge: 344 -> 345), 17.4 309, 17.5 312, 17.6 311, 17.7 307, 50.0 306, 50.1 317, 50.7 321, 53.2 346: switches and beaten rooms - 43.5 43.6 43.7 scenes on the way - 42.5 the duke beaten.

## Facts
- Golems 119 / 147 / 148 that are no enemies are THINGS (see.gd STONE, numbers 188 .. 191; below 192, above are goods): they march (291 299), carry him (301 332 351, condition 45 = he stands on something), are switches when something lies on their head (323 330).
- `_reach_up` 40 here: balls and crates go on heads 36 high.
- Passages behind some doors are drawn lower or higher than the door: `square()` levels them, so all rooms close on one map (dungeon_joins.py); 21 groups of at most four share a cave.
- The duke: EnemyAI_Duke; gives in below 100 of his strength (condition 107).

## The user (2026-12-26)
- No walls in the middle of a room where the original has none (first trial of 315 338): only the outer walls are built.
- The dashed line of gold along the deep is left out, here and in the waterfall shrine (dungeon_rooms.py GOLD empty): new floors of 176 179 180 181 lie in `lktest/aussen/brunnen/wasserfall_neu`, to be copied to the live `dungeon_rooms/` with the merge.
- Rooms joined and in the look of the other shrines.
- Doors (tool of the session, every way out, headless): 159 ways; all without a gate pass. The rest have a gate that is shut on purpose (riddle or one way). Found by it: the cave opened wall cells behind the doors 315 W, 338 N, 350 W (step in the doorway); the way through a door goes first now (dungeon.gd `_read_room`).
- Swords (fire.gd `kind`): fire = Magic Sword 1.75, bolt = Thunder Sword 2.0, ice = Ice Sword 1.5 (MagicSwordBoost). Hits after the original's pictures: small black skull over crossed bones in a white discharge, by turns with the black shape (since 2027-01-02, before that the bones of our skeleton), crystals of ice that grow round him and burst.
- Lights: the original's wall lights stand as bowls of fire on posts in the water at the same places (tools/cavern.py; where the neighbour's floor joins there is no room for one). The little wall candles hung in the air, the cave has no wall there (user 2026-12-26).
- All 64 rooms compared with the pictures of the original (354 has no picture): holes of 301 332 351, thorns of 310 and gold plates of 342 added. Every chest reached except the duke's three (348). 328: throw the crate from the pillar on to the switch, ride up. 331: lead one worm into each pit, step on the fourth plate.
- 2027-01-02: the golem statue (139) of 310 321 324 is an enemy with one heart (dungeon.gd BREAKS): 321 the switch and 324 flag 12.4 wait for it. 321: from the ball before it with the sword, or over the ball with the whirlwind of the Ice Sword in a jump.
