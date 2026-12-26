# AREA EAST ("ost"): Helga's swamp, back court of Mercator, the woods, the Greenmaze, the tunnels

## STATE (2026-12-26 16:00)
Robot runs headless on a trial land of ALL rooms of the area; helpers in `lktest/aussen/ost/scratch`: weg.sh / dun.sh (one run), run.sh LIST (three at a time), erg.sh (result), tour.py (every border there and back), netz.py (which exits
reach which), karte.py (walk map of a room), umweg2.py (what the drawn land allows and the original does not), film.sh / filmd.sh / fps.sh (invisible pictures, frame rate).
| group | rooms | state |
|---|---|---|
| 1 | 443 444 441, hut 480 | done and proven: borders both ways incl. 447, platforms, crates, mud (half a heart a second), ghosts out of the bones; hut in and out |
| 2 | 638 639 640 645 | done and proven: back door shut without key (7.6), 638 <-> 639 <-> 640, fountain dry only after 14.1, tunnel 638 <-> 645 <-> 460 with its ladder.  Button of 640: proven by area kerker |
| 3 | 460 506 540 521 500 507 520 519 | done and proven: all borders both ways; 460 north shut by the sacred trees until the Axe Magic fells them (46.5 46.6); chest 500; 519 -> 484 only prepared (area destel) |
| 4 | 556 557 571 558 559 569 570 573 572, 560 .. 568 | done and proven: all borders both ways, all 18 vines, all scenes, chests 560 566 (after switch 50.6) 570 571 (after its enemies); 569 -> 532 (cave) not built |
| 5 | 574 .. 591 | done and proven: every plate, door, ladder and vine walked, holes of the maze (560 563 565 566) with the vine up again, golem of 576 (switch, 14.2), chests 582 (2) 583 585 (2) |
Random walks (roam 4000, two seeds, 31 rooms): 0 script errors, no 'no ground in', no 'over the ground'; four times 'NO GROUND' for a moment at a bank (444 500 565 569), he came on by himself.
umweg2.py: in the maze he reaches exactly what the original allows; no way round the trees of 460.

## Flags (who sets them)
34.0 dance of the gnomes (563) - 34.1 gnome (560) - 34.2 gnome (562) - 34.4 the push off the ledge, 34.5 his hint (567) - 34.6 hint (567) - 34.7 the one in the hedge: Restoration (567) - 36.0 the hurt dog got an EkeEke, 36.1 36.2 36.3 he leads (560) -
36.4 whistle from Cutter (560), 36.5 Cutter leaves - 36.6 Friday's idea (564, only with the whistle) - 38.0 whistle heard, 47.2 .. 47.5 the four trees fall (564) - 38.2 Sun Stone taken (bag "sun_stone") - 40.5 Kayla, Ink and Wally lost (567) -
13.4 all enemies of 565 - 13.5 all enemies of 568: the golems step aside - 50.6 switch of 566: chest appears - 26.7 Old Gol has told who he is (561) - 46.5 46.6 (460), 47.6 (570) sacred trees, only with the Axe Magic (bag "axe_magic") -
7.6 back door (638, key) - 14.1 button (640) - 33.1 .. 33.4 vines rolled down (580 590 589 581) - 14.2 golem (576)

## Ours, not as the original
- 460: a bank (cells 10 and 13, rows 1 .. 3) beside the sacred trees: over the meadow one got round them.  571: the chest stands half a cell further south, else he cannot stand before it.  566: a jump reaches the steps to the chest without the crate.
- 564: while the whistle calls, the original shows Cutter's place (560); here the two are only heard in the distance.  Old Gol, the gnomes, Cutter speak the lines of the player's game by number.

## Shared files changed
landscape.py: lists "maze" (every pine beside a passage stays on its cell, four of ten behind it) and "exact" (no ramps on stairs of single cells) of land_*.json, "deep" cells of a basin that runs dry (638); landscape.gd: trees of these rooms open round the line of sight (TREE window);
route.gd: `_before` (a border counts by the middle of its passage, not by the strip of the land), second kinds of enemies; robot.gd: `exit` out of a house, `quick:item`, `pad:ROOM` works again, tells where a way ends, bushes count as steps;
areas.gd / dungeon.gd / route.gd: folder `ost_rooms` for this area; story_rooms.py: rooms with "story" in land_*.json; town_rooms_data.py: 480.

## Models of its own (assets `ost_things/`, recipe `recipes/ost_things.py`; `ost_rooms/`, recipe `recipes/ost_rooms.py`): to be copied to the live assets
Vine Vine_Roll Fire_Ring Field_Helga Cloth_Blue Fountain_Dry Ring_Saturn Axe_Magic Whistle; floors and walls of 645, 574 .. 591 (Dun<N>_*) and 480 (Room480_*)

## Open
- Helga's quest (optional, late): the dog in the house 592 of Massan (character $04) speaks after 36.4 and sets 39.4; then 480: Helga turns Nigel into a dog (CSA_0124 / 0125), the hatch opens (39.6) -> 479 (exits: 480, 786) -> tree tunnels 786 .. 802 -> 802: 39.7.
  Needs the rooms 786 .. 802 (no area has them) and Nigel as a dog; until then the hatch in 480 stays shut, as in the original before 39.4.
- Frame rate at 1280 x 800, picture runs of all rooms of the trial: 455: 78, 506: 72, 560 and 564: 57 pictures a second.
- 569 -> 532 and the tree warps: no room behind them yet.
