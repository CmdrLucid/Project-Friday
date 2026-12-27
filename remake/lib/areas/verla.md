# Area VERLA (helper, 2026-12-26): notes for the lead

Flags are written as in the remake: byte.bit in DECIMAL (`docs/FLAGS.md` has the byte in hex: $28.4 = 40.4).

## Rooms
| room | what | state |
|---|---|---|
| 711 / 712 | Verla, taken / freed | outside with houses B C D E, church, dog house, round well, own well with shaft and ladder; robot: attack, all doors, well, people |
| 474 467 543 | shore, beach, pier | robot: borders both ways, sign, pier |
| 495 497 | the ship at the pier of Verla / at sea, scenes of the voyage only: room files `out495` `out497`, NO part of the land (own ground = `Out493.glb`) | robot |
| 463 528 531 530 529 | behind the tunnel, the wood road up to the hole into the mines | robot: every border both ways, chests 139 and 140. The upper part of 463 and 528 .. 529 can only be reached from the mines (529 <- 260), as in the original: from the plateau he jumps down into 463, not up again |
| 468 469 470 499 | fisherman's hut, stairs in the rock, meadow before the mines | robot: borders both ways, chest 143, hut, door 238 shut |
| 459 461 | the mountains behind Mir's tower | robot: borders, chest 137 over the platform that glides, 138 over switch and lift, ladder down to 462 and out again, way back north; tunnel 466 shut before 40.0, open after |
| 466 462 | tunnel, home of the fairies (`dun`, area `verla`, kit of the green rooms of the thieves) | robot |
| 466 since 2026-12-27 | cave round the tunnel (`cavern.py` look "pass", in GROUPS alone so that the rock follows its bends; `wild` = no fires) | robot both ways, pictures |
| 462 since 2026-12-27 | Twinkle as a home (user: 'ja mach so'): cave round it (`cavern.py` look "twinkle", NICHES, UPRIGHT, SHAFTS), the four dark openings of the drawing = doors of the fairies (`recipes/twinkle_things.py`; doors, lamps, ivy are OURS), sisters Rose and Sky with colours of their own (`tools/fairy_colours.py`, OURS), each before her door | robot: both talks, three EkeEke, ladder in and out; pictures; models approved 2026-12-27, in git |
| 713 715 717 719 721 722 724, 499 | houses, shop with island map, church | robot: ways, words at stages 26 / 27, wares |
| 722 (dun) | the same house while the golden knight holds it | robot: fight, 38.4, out by the door |

## Flags (who sets them)
| flag | set by | effect |
|---|---|---|
| 38.1 | lighthouse repaired with the Sun Stone (built 2026-12-26: castle.gd rooms 627 / 628 / 629, scenes 206 .. 208, needs 38.2; mercator.gd: dark tower and people of Ryuma from 32.5) | 641 -> 644: the sailor before the pier asks; 493 -> 494: people on the ship |
| 27.1, 43.4 | sailor of 641 says yes (scene 209 = CSA_00D1) | he steps aside (WaitFlagSet 43.4 in his program) |
| 40.4 | voyage (scene 210 = CSA_00D2) | 493 -> 496: no ship any more, nobody aboard; second overworld music ($12) everywhere (LoadRoomMusic $0029E8) |
| 38.3 | the three white knights of 711 are beaten | they do not come again |
| 38.4 | golden knight of 722 beaten | house 722 is the house again; nothing else asks for it |
| 40.0 | Marley beaten in the mines (NOT built) | 711 -> 712, houses 713 .. 725, words (stage 27), boulder of 459 / 466 gone, chest 194 in the well, the shopkeeper is well, Life Stock in the shop |
| 40.1 | present told in 722 (scene 221 = CSA_00DD) | once only |
| 56.3 | Friday in 461 (scene 329 = CSA_0149, line 0849) | once only |
| 56.4 | (cube of 462, CSA_014A / 014B) | then she says nothing there any more |
| 28.5, 28.6 | the two fairies of 462 spoken to | second words |
| twinkle_3 .. 5 | our own: the three EkeEke of 462 taken | |

## Facts read in the ROM
- Conditions: 97 (TA_61) = Nigel on cells 20 / 21, 28 of 711; 98 = an enemy is alive; 99 (TA_63) = row 14 of 722; 128 (TA_80) = top of the ladder of 462.
- `LookupChestContents` ($09EB.., chests1.asm) counts the chests of a VERSION of a room from its ORIGINAL room (GetOriginalRoomNum): the chest of 712 is number 194 with the THUNDER SWORD (content 3), not 195.  `dungeon_room.things` gives the wrong number for such rooms.
- Voyage: 210 = line 0744, fanfare, DisplayIslandMap 0 (first 7 dots), 40.4, room 497 at cell 27, 24; after 4 s + 240 passes 211 = DisplayIslandMap 1, room 495 at 26, 35; 213 = 0745 0746, playback 45 (he walks off the ship), 214 = 0747, room 543 at 33, 28.
- 471 (`VERLA_MINES_EXIT_TO_DESTEL`) and 238 / 260 (entrances from 470 / 529) belong to the mines.
- Shop 719: every line asks for 40.0 (code $025EA0 on): 00CC .. 00D8 ill, 00D9 .. 00E2 well.


## Shared files changed for this area
- `tools/landscape.py`: `"stairs"` of `land_<area>.json`: on these rooms the ramp over the steps is made from the heights of the way alone (before, the cliff beside it tilted the stairs by up to 79 units: 468 469 could not be walked). Other rooms: unchanged.
- `godot/landscape.gd` (shader): a way that climbs up to about 45 degrees keeps its colour, no bare rock across it. This one is seen on the WHOLE island.

## Models (own, wait for the user's OK): `verla_things/`
Well_Verla, Thunder_Sword, Cave_Arch_High (mouth of a cave in a high cliff, 459 463 470; `recipes/verla_things.py`).

## Checked
- `roam:4000` twice in each of the 14 outdoor rooms and 458, on the last land build: no script error, no 'over the ground'. Before the merge of 950b13dc ('steps up on a bank') `NO GROUND` in 459 (33.6, 18.9: caught for good), 467, 474, 529, 543, and once a rescue loop in 458 at the border to 457; after the merge 459 467 474 529 711 458 again: nothing any more. The trial land has no 457: look at that border again on the whole island.
- No way round over the land: from 458 nobody gets to Verla but through 466, nobody to the ledge of chest 137 but over the platforms, nobody up from 463 to 528.

## Open
- 461: hedges stand where the original has pines (they would hide him); from the way he can jump over one hedge at 22, 28 and leave out the switch. By the cells of the ROM that jump is possible there too; not tried in the original.
- 470: the piece of cliff round the cave mouth stands a little loose at its right edge.
- 468: the stairs lie in the shadow of the cliff and are hard to see from the usual camera.
- 529: the hole is a pit of earth, in the original a square shaft of grey stone; belongs to the mines (260), leads nowhere yet.
- Before 38.1 he may walk on to the pier and the empty ship of Mercator (as in the original), but nobody sails.
