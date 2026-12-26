# AREA EAST ("ost"): Helga's swamp, back court of Mercator, the woods, the Greenmaze, the tunnels

## STATE (2026-12-26 15:15), robot runs headless on a trial land of all rooms (scratch `lktest/aussen/ost/scratch`: weg.sh, dun.sh, run.sh LIST, tour.py = all borders, netz.py = which exits reach which, karte.py = walk map)
| group | rooms | state |
|---|---|---|
| 1 | 443 444 441, hut 480 | proven: borders both ways incl. 447, platforms, crates, mud, ghosts out of the bones; hut in and out.  479 / Helga's scene (needs flag 39.4): not built, hatch shut |
| 2 | 638 639 640 645 | proven: back door shut without key (7.6), both ways, fountain dry only after 14.1, tunnel to 460 and back.  Button of 640: proven by area kerker |
| 3 | 460 506 540 521 500 507 520 519 | borders both ways proven except where noted below; 460 north shut by sacred trees (46.5 46.6) proven; 519 -> 484 only prepared |
| 4 | 556 557 571 558 559 569 570 573 572, 560 .. 568 | all borders walked both ways; scenes proven one by one (table below); chests, vines, jump places: in work |
| 5 | 574 .. 591 | built (models, plates, vines); 580 and 575 proven with fall and climb; the others not walked yet |

## Flags (who sets them)
34.0 dance of the gnomes (563) - 34.1 gnome (560) - 34.2 gnome (562) - 34.4 the push off the ledge, 34.5 his hint (567) - 34.6 hint (567) - 34.7 the one in the hedge: Restoration (567) - 36.0 the hurt dog got an EkeEke, 36.1 36.2 36.3 he leads (560) -
36.4 whistle from Cutter (560), 36.5 Cutter leaves - 36.6 Friday's idea (564, only with the whistle) - 38.0 whistle heard, 47.2 .. 47.5 the four trees fall (564) - 38.2 Sun Stone taken - 40.5 Kayla, Ink and Wally lost (567) - 13.4 all enemies of 565 -
13.5 all enemies of 568: the golems step aside - 50.6 switch of 566: chest appears - 26.7 Old Gol has told who he is (561) - 46.5 46.6 (460), 47.6 (570) sacred trees, only with the Axe Magic - 7.6 back door (638, key) - 14.1 button (640) - 33.1 .. 33.4 vines rolled down (580 590 589 581) - 14.2 golem (576)

## Shared files changed
landscape.py: "maze" of land_*.json (pines stay close on their cells), "maze" list in the land's json; landscape.gd: trees open round the line of sight in these rooms; route.gd: `_before` (a border counts by the middle of its passage), second kinds of enemies;
robot.gd: exit out of a house, quick:item, tells where a way ends, bushes count as steps; areas.gd / dungeon.gd: folder `ost_rooms` for this area; story_rooms.py: rooms with "story" in land_*.json; town_rooms_data.py: 480.

## Models of its own (assets `ost_things/`, recipe `recipes/ost_things.py`; `ost_rooms/`, recipe `recipes/ost_rooms.py`)
Vine Vine_Roll Fire_Ring Field_Helga Cloth_Blue Fountain_Dry Ring_Saturn Axe_Magic Whistle; floors and walls of 645, 574 .. 591, 480

## Open
- Helga's quest: dog in Massan (character $04) after 36.4 sets 39.4, then 480 -> 479 -> 802 -> 39.7 (Saturn Stone).
- Picture runs, frame rate with the dense pines, umweg.py for the gated rooms.
