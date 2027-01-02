# What the user found while playing the remake (2026-12-25, evening), who works on it, state

One line per point; done only with a check in motion (LESSONS). M = agent Mercator, P = agent land, S = agent story, L = lead.

| who | place | what he said | state |
|---|---|---|---|
| L | 174..182 | rock bends / whole sides sink and pop, torches change height | LIVE (rock never moves, camera comes nearer); wait for his look |
| L | 179 182 | water where one falls into the room below | LIVE (dark gulf with mist); wait for his look |
| L | 174..182 | torches on stalagmites look arranged | LIVE (only beside doors) |
| L | 174 -> 175 and the other level doors | the way leads into water, behind the door there is floor: show the neighbour, best no change of room at all | LIVE: 174 + 175 and 177 + 178 lie in one common cave and see each other; the short fade at the door is still there. OPEN: the same for all dungeons where rooms lie side by side ('solche Verknuepfungen generell anschauen'); not possible where the original puts rooms over each other (178 / 180 / 181) |
| L | 180 | drawn floor he cannot walk on | LIVE (43 cells opened) |
| L | 627 | from the lighthouse one saw the old harbour | code done (lookout.gd), 4.5 s to come in: too long |
| L | 0..30, 104.., 646.., 750.. | dungeons as closed rooms with vaults (approved from pictures) | LIVE; wait for his look |
| S | 707 | after following Linda upstairs he is stuck in the floor | done, checked (height 0 after 680, 708 and 710) |
| S | Mercator | the shape of Pockets is lost outdoors | done: kept in the whole town (the original loses it in 630 / 638), gone outside the gates (454); no sword, no lifting while he has it |
| S | 707 / 710 | found out, leaving his room: he floats in the air, hangs at the lantern, Arthur stands inside Nigel, then behind him after the stroke | done: he stands where the original has him before the walk begins, people of a scene no longer lift or stop him; checked by positions through 680 707 708 707 710 |
| S | castle | the old man who leads him walks, Nigel runs | done: led he walks at the pace of the one before him (55 59 51, 52 to 97, 53) |
| S | throne room | a picture on the left wall flickers terribly | done: a narrow picture hung in the same plane inside the wide one (51, 59, 103), taken out; the edge of the gallery in 59 flickered too: ROOM=59 of castle_rooms must be built again |
| S | throne room | the duke leaves over the stairs in the air | done: everybody in a scene stands on the ground, all rooms with a story |
| S | throne room | spoke with the maid standing askew to the door: Nigel hangs, controls off, game stuck | done: he goes to where the walk begins, finds the way round, is put there after 1.5 s without a way, 5 s without anything moving give the controls back; 12 places round the maid |
| S | all talk | every character its own sound of speech (children, women, Zak ..) or another pitch | done: the sound of the original per figure and per special character (voices.gd), pitch by kind is our own; needs game_sounds.py --voices once; his ear decides |
| M | inn | rock pierces the inn | LIVE; wait for his look |
| M | house doors | own sound, door swings open (original: vanishes) | LIVE; wait for his look |
| M | well | bushes and water in the well; one can jump in and climb out | LIVE; wait for his look |
| M | beside the high house, room of the well | the WATER is missing, there is a mound of earth now | LIVE; wait for his look |
| M | 630 | a piece of the castle wall is missing | LIVE; wait for his look |
| M | drawbridge | does not rest on land | LIVE; wait for his look |
| M | harbour, crates | bushes in the crates, also in buildings | LIVE; wait for his look |
| M | castle, behind the two guards | grass on a stone floor | LIVE; wait for his look |
| M | before the castle entrance | bushes in blocks of stone; check this everywhere | LIVE; wait for his look |
| M | castle gate | one walks through a black wall: show what lies behind | LIVE; wait for his look |
| M | castle garden | no reason why he cannot jump on the hedges | LIVE; wait for his look |
| M | Mercator | gulls only at the harbour, not over the town | LIVE; wait for his look |
| P | outdoors | pop-in and pop-out | LIVE; wait for his look |
| P | outdoors | seams between old rooms | LIVE (2026-12-26): land goes on beside the way at its height, thickets instead of walls, round banks, winding ways; picture welt/AKTUELL_uebergaenge.png; wait for his look |
| P | outdoors | low poly pines far away look terrible: fewer pines and one good form everywhere, a little simpler if need be | code done: one pine (2252 triangles) at every distance, 7000 instead of 11900; he must see welt/AKTUELL_tannen.png first |
| P | meadows | flowers move strangely round Nigel | code done: only what his legs brush leans along and swings back, nothing moves round him; seen in a series of pictures |
| later | all | every surface that looks walkable is walkable, every bush that looks jumpable is, also where the original had no way | open |
| L | 750 | jump from the yellow platform to the grey block possible, but very hard ('ein Stueckchen ran') | LIVE: jump help reaches farther; to be judged by him |
| L | all | Nigel's strength grows with the number of his hearts in the original: check and do the same | LIVE (2026-12-26): formula of the original for sword and thrown things (training.gd _stroke_power: most hearts / 4 - defence of the enemy, at least one heart); never weaker than before, felt with more than 2 x defence + 4 hearts (white slime from 11, yellow orc from 15, dark red orc from 33); robot fights checked, his feeling missing |
| L | between Gumi and Ryuma | the room with the magic sword and the rooms on the way there are missing | built 2026-12-26: 429 430 442 477, climb solved by the robot; wait for his play test |
| L | dungeons | talking to Friday when she waits at a door does not work | done: X drew the sword, _person_ahead did not know her; tested with real button presses (robot `pad:X`) in 0 and 179 |
| L | thieves, Nole | caves as in the waterfall shrine (pictures were good, he said yes) | LIVE (2026-12-26), all rooms looked through and walked by the robot; wait for his look |
| L | crypt | no shafts of light from above | LIVE |
| L | 647 | partition walls in the picture of the joined rooms look wrong | LIVE: walls and vaults of a room end before its neighbour |
| L | classic, Landstalker.sh | outer controller through Steam in desktop mode | done, confirmed by him (2026-12-26) |
| L | gates of Mercator | in the shape of Pockets he cannot leave the town, Friday stops him ('You can't go outside looking like that') | done (route.gd _stopped_at_gate, gates to 454 and 457), wait for his look |
| P | outdoors | bushes slimmer too, like the pines | LIVE (pine 2252, bush 1448 triangles, one form for every distance; he said yes to the picture) |
| L | dungeons | no loading between rooms, as outdoors ('das ist hier auch nicht mehr noetig'): first 174 / 175 and 177 / 178 | LIVE for these two pairs (dungeon.gd rooms_here: both rooms set up at once, crossing takes 0.2 ms, who is beaten stays beaten). LIVE 2026-12-26 also in the thieves' hideout (184 187 190 191, 188 189, 194 195, 196 197 198 200, 199 201 202, 203 204 205 212, 206 217 218 221, 210 213 214, 215 216) and Nole's cave (144 146 157, 149 151, 153 155 156). LIVE 2026-12-26 also swamp shrine (0 3 6 7, 1 9, 10 11, 2 4 8, 12 19 20, 13 16, 17 18, 21 22 23 24, 28 29), crypt and dungeon (646 647 648 653 655, 650 651, 108 109), tower (755 756 757, 758 760 761 762, 771 774, 779 780); the other doors keep the short change: rooms lie over each other, are stairs / plates, or one would hide him in the other |
| L | 174 175 | bridges stand on stones | LIVE: they hang free |
| L | 177 | behind him only a wall of rock when he has come in | LIVE, with an arch full of daylight |
| L | 180 | stone in the entrance, water light on the wall | LIVE |
| next | 663 | the corridor below the well does not exist yet: he drops into the dark and jumps out again | LIVE (2026-12-27): it is the way to the casino, barred until 42.5 and with a ticket; the games are not built |
| L | all | sprint on R2 as in the classic game | LIVE: 1.5 x as fast (keyboard Ctrl), leans forward, longer steps, wider arms; jumps keep their length |
| L | towns | peephole shows houses hollow: only for the high walls | LIVE; he wonders whether even the walls need it, one can turn the camera |
| L | all | orcs too slow; worms do not vanish into the ground and spit bubbles; mushrooms without spores; skeletons without lunge and jump attack (without Nigel's jump sound) | LIVE (2026-12-26): as in the original, see HANDOFF 0a834; wait for his look |
| L | all | Codex's enemy figures shall replace the old ones, with animations | LIVE (skeleton, lizard, ninja, golem in three colours, unicorn, spectre, corpse); all colours since the same evening; wait for his look |
| L | 427 (458) | the first mushrooms between Massan and Gumi are false ones but count as enemies | LIVE: all three of 427 and three of 458 harmless |
| L | inns 598 608 623 701 | the island map: our island in HD, name of the place, Friday hovers where he is | LIVE (2026-12-26, island.gd); places and sizes agreed, wait for his play test |
| later | Mercator harbour | the same map on the voyage to Verla | ready (island.gd voyage), connected when Verla exists |
| L | outdoors, everywhere | walks on the spot without an obstacle; level ground he cannot enter | LIVE (2026-12-26): meadow beside the ways is ground; bushes may need a jump; wait for his play test |
| L | outdoors, everywhere | rows of stones, stone on the way, untidy sand banks, dark strip (446), sand on the way (451), meadow in the sand | LIVE as rules for the whole land; wait for his look |
| L | 458 (464) | plants in the way to the chest | LIVE, robot jumps to both chests |
| L | Mercator, Ryuma | slabs sunk beside a house and before the church; firs beside the woman at Fahl's window gone | LIVE |
| L | Mercator, story | guards do not ask for the pass, wrong triggers (fortune teller, Madame Yard, fountain 638 with Arthur), merchant and ship too early, no whirlwind before Mir's tower | LIVE after the original (mercator.gd), whole chain played by the robot; wait for his play test |
| L | 638, 636 | statue turned round | LIVE: looks at the viewer as drawn, those of 636 mirrored |
| later | 639 640 645 | back court, tunnel to the Greenmaze | not built |
| L | all | the rest of the enemies as in the original, poison of the red mushroom, the other colours in the new form ('mach die offenen Punkte') | LIVE (2026-12-26): HANDOFF 0a836; wait for his look, above all whether unicorns (48) are too hard |
| L | mummies 35 36 | 'Mumien umklammern' is new to him, not in the original as he knows it; 'lass mal, find ich ggf. gut' | STAYS (user 2026-12-26). In the code of the original there is only the draining of life while he stands close before it (EnemyAI_Mummy1 state $24, $40 every 40 passes, no pose of its own; read, NOT seen in the run); the arms round him (clip Grab) are our own. Also only read, not seen: the unicorn's jump back, the leap of the giant. Our own: sparks at the parry, look of the shot and of the poison, rests after a blow, at most two strike at once |
| L | 782 784 | 'greift Mir auch schon richtig an? und Miro?' | LIVE (2026-12-26), both fights watched and logged in the original. Mir was far too slow (1.15, there 4 = 3.0 here) and the ball too (4 there, 3 hearts of attack); the ball flies only along the four directions, Mir runs straight, does not cast with Nigel near and is caught in corners ($1ABF36, EB_B33). Miro: pace 0.75, three rounds of strikes at Nigel's heels, strikes again at once when he dodges ($1ABC16, behaviour $181); dodge, leap were right. Own: after three blows in a corner Mir shoots out past him; Miro waits 28 passes between two strokes (16 there = 21). Wait for his look |
| later | harbour 641 (643) | dark because the Sun Stone is stolen, not because of a night (user 2026-12-26) | people of that time are in (32.5 to 38.1), the darkness itself is not built; AGREED: comes with day and night; while the stone is gone the lighthouse gives no light, harbour and coast are dark at night, bright by day |
| later | outdoors, everywhere | a change of day and night (user 2026-12-26) | wish, not begun |
| L | sword | red blade, fire when striking, effect and damage of the full charge, pillar of flame with a black shape, gauge in the HUD, to be put on in the menu | built 2026-12-26 (fire.gd, training.gd, hud.gd, menu.gd), looks agreed from pictures; wait for his play test |
| L | 430 | jump between two stones of nearly the same height is awkward; more green before the chest; last yellow stone too high, then up to the ground; one can walk past everything on the grass strip on the right | corrected 2026-12-26: half steps between stones are walked, ledge 3 x 3 cells, stone nearer and 8 lower, meadow shut; robot climbs it, no way round found; wait for his play test |
| L | every house (church of Mercator) | the Magic Sword is put away after going in and out | LIVE: was missing in the list of what he carries along |
| L | all | cyclops (and orcs) with their weapons make Nigel's sound of landing | LIVE: the swing of a weapon instead |
| L | 450 and others | the mound of a worm under the ground trembles strongly | LIVE: it lies still, swells slowly when it travels |
| L | 442 429 430 (all outdoor borders) | an invisible wall, he jumps and does not come down, climbs into the sky jump by jump | LIVE 2026-12-26: he was counted in a room that had no ground there (some 900 cells of the island). Neighbours now share the ground round every border (`route.gd _shared`), a rescue puts him back should he ever stand on nothing (`_never_in_the_air`). Proof: robot job `roam` (random running and jumping), `lktest/schwert/irren.sh`, `besitz.py`; not played by the user yet |
| L | 430 | one can walk past the climb on the grass strip on the right | LIVE 2026-12-26: new island, no way round (`umweg.py`); the climb done three times from the foot to the top by the robot |
| L | outdoor rooms with slimes | (found by the robot) over the border and back at once: slimes without a body, thousands of script errors | LIVE: `training.gd _new_foe` |
| L | outdoor banks (429 445 474 459 711) | he runs on the spot beside a bank, only a jump frees him | LIVE 2026-12-26: he steps up on the bank by himself after 6 passes (`route.gd _never_in_the_air`); robot `roam` 6 runs without a hang, not played by the user yet |
| L | 52 85 98 454 644 | hide rules 'this one and all after it' act on one figure only (`acts.gd _setup_story`; found by the helper of Destel) | OPEN: check these rooms against the original |
| L | Magic Sword | no sound when it is charged; no flames on the sword in the HUD; the red trail harder to see than the white one; a dodge in time fills the charge instead of the slow time | LIVE 2026-12-26: sound and flames gone (glow and flash stay), trail denser and redder (compared in pictures), a narrow escape = + half of the charge at once (`training.gd ESCAPE_FILLS`), no slow time, no double hit with this sword; the first sword keeps the double hit, its slow time is off too (user, same day). Robot job `evade`; not played by the user yet |
| L | 433 (7,7) 463 (25,4) 482 (11,25) | he would stand on air: the bush of that cell was missing in the island (found by the tool) | LIVE 2026-12-26: bushes stand there, seen in pictures, robot walks clean; 641 (45,14) was a false alarm, a bollard carries him |
| look | 443 459 484 488 567 711 726 | the new outdoor areas, `~/Project-Friday-Test/Neue_Gebiete.sh` | LIVE 2026-12-26, robot only; wait for his look and his OK of the models |
| L | 710 707 | Nigel and Arthur stand in the wrong places | measured against the original, same places now; robot, wait for his look (2026-12-27) |
| L | scenes | X talks to people while a scene runs | done; robot, wait for his look (2026-12-27) |
| L | all | figures must not simply vanish; the duke goes out by the door | they walk to the nearest door and out; robot, wait for his look (2026-12-27) |
| L | 86 | behind the maid he hangs at the stairs | hops without a stop; robot, wait for his look (2026-12-27) |
| L | 98 100 | Ink / Wally runs out of the map | same dance as the original; robot, wait for his look (2026-12-27) |
| L | houses, castle | plain sword instead of the Magic Sword, the gauge stands still | done; robot, wait for his look (2026-12-27) |
| L | houses | figures turned wrong | 133 of 199 were turned; only from walls now; robot, wait for his look (2026-12-27) |
| L | 85 | a guard runs to the right, Ludwig is gone, it does not go on | done; the length of the piece: another session; robot, wait for his look (2026-12-27) |
| L | crypt | enemies unseen, unseen stairs seen, stone arch in the narrow door | done (647 .. 659); robot, wait for his look (2026-12-27) |
| L | fights | no falling and no Friday with an EkeEke | done; robot, wait for his look (2026-12-27) |
| L | 443 | crate cannot be lifted, platforms move unseen | done (after leaving a house); robot, wait for his look (2026-12-27) |
| L | Mercator | drawn into houses he only passes | he has to walk towards the door; robot, wait for his look (2026-12-27) |
| L | 630 | drawbridge only by jumping | walks over it; robot, wait for his look (2026-12-27) |
| L | 48 and all unicorns | posture odd, not threatening beside the drawing; neck, muzzle, eyes, mane, legs | LIVE (2027-01-02, HANDOFF 0a923): rebuilt, he likes the pictures; wait for his play test |
