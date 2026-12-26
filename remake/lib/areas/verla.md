# Area VERLA (helper, 2026-12-26): notes for the lead

Flags are written as in the remake: byte.bit in DECIMAL (`docs/FLAGS.md` has the byte in hex: $28.4 = 40.4).

## Rooms
| room | what | state |
|---|---|---|
| 711 / 712 | Verla, taken / freed | outside with houses B C D E, church, dog house, round well, own well with shaft and ladder; robot: attack, all doors, well, people |
| 474 467 543 | shore, beach, pier | robot: borders both ways, sign, pier |
| 495 497 | the ship at the pier of Verla / at sea, scenes of the voyage only: room files `out495` `out497`, NO part of the land (own ground = `Out493.glb`) | robot |
| 463 528 531 530 529 | behind the tunnel, the wood road up to the hole into the mines | see below |
| 468 469 470 499 | fisherman's hut, stairs in the rock, meadow before the mines | see below |
| 459 461 | the mountains behind Mir's tower | see below |
| 466 462 | tunnel, home of the fairies (`dun`, area `verla`, kit of the green rooms of the thieves) | robot |
| 713 715 717 719 721 722 724, 499 | houses, shop with island map, church | robot: ways, words at stages 26 / 27, wares |
| 722 (dun) | the same house while the golden knight holds it | robot: fight, 38.4, out by the door |

## Flags (who sets them)
| flag | set by | effect |
|---|---|---|
| 38.1 | lighthouse repaired with the Sun Stone (NOT built, lead) | 641 -> 644: the sailor before the pier asks; 493 -> 494: people on the ship |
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

