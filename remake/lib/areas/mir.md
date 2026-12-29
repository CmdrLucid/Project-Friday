# MIR TOWER (area "mir", rooms 750..784): state, facts, open points

## STATE / NEXT STEP (2026-12-24 night, second session): MIR READY TO OPEN
**One robot run from the entrance (751) to Mir and out with the Purple Jewel**, real inputs, no 'god', one process: `arbeit/lauf.sh ganz lauf/a.txt lauf/b.txt lauf/x.txt lauf/c.txt lauf/d.txt lauf/e.txt` (14 hearts, starting equipment). Rooms in order: 751 755 756 751 752 750 756 751 753 754 750 754 751 758 761 763 761 758 762 763 765 776 767 770 777 772 771 774 771 772 775 772 777 778 779 780 782 783 784 783 781 -> outside (475). Repeated twice at the end, both through. Only help: 10 hearts more than the four of the start; he fell a few times in the fights and was put back to the door of that room as in the game.
Flags set on this way: 22.5 22.6 22.7 (Mir's questions) 3.1 (bridge 752 -> 753) 23.0 (garlic) 5.3 (platform 763) 23.1 23.2 23.3 23.4 (Miro 762 778 779 783) 8.1 (key door 779) 23.5 (Miro beaten 782) 23.7 (Mir beaten 784) 23.6 (jewel 781).
**Every way out of 750 .. 784** leads to the right room (`arbeit/tueren.py`); 767 -> 776 is shut on purpose (thin platform), 771 -> 774 and the plates of 770 need their switch (used in the run).
**Also proven one by one:** chests 750 751(monster) 754 (4 empty, 4 monsters) 755 757 (barrier 56.7, ladder) 759 760 761 774 779 781; lifts 751 <-> 755 and 764 <-> 759; Miro's blow without garlic (758: one heart, back to 751); 766 switch wakes the mushrooms; 768 769 764 plates; 772 773 778 gates 'all enemies down'; 775 priest: EkeEke 15, Detox Grass 20, Record Book (save with dun 775), nothing leaves unpaid.
**Not tested:** loading that record from the title; the wall signs (753, 760, 759; the one of 759 stands on a ledge that a jump of 28 does not reach, crate or not, in the original as well by the numbers); the chest of 780.
**Outdoors (new):** 475 with the tower (`recipes/mir_tower.py` -> `mir_tower/Mir_Tower.glb`), 465, 464: ground, plants, orcs, sea; robot: 751 -> 475 -> 465 -> 464 and back into the tower, jewel (781) -> 475. Build: `tools/room_cells.py N`, `tools/outdoor_room.py N`, `ROOM=N build_asset.py outdoor_ground`. Open there: the vine in 465 (to the ledge 11 high) is not climbable yet, 464 -> 458 waits for the room 458, only looked at from two sides, no music check.
**Next step:** the lead opens the area ("mir" in OPEN of godot/areas.gd); the way there needs 458 / 461 / 466 (not built) or the test start.
- Changes in shared files (second session): robot.gd (god stays, walks in by himself, `fight` `way` `exit` `pad` `use` `life` `mortal`, STRICT, TRACE), climb.gd (`edge` of a ladder), dungeon.gd (a falling enemy waits above his head instead of sticking in him: 772), first session: acts.gd (PEOPLE a var, `_command`), training.gd (extends climb.gd), dungeon.gd (`key_door`), hud.gd + hud_icons.py (Garlic), village.gd + slots.gd (a record made in a dungeon).
- outdoor_room.py: EXTRA[465], EXTRA[475], `cells` (cells by hand), SHOWN + 458 464 465 475.
- New models, user OK 2026-12-24 ('Neue Modelle freigegeben'), in git: `mir_tower/` Mir_Tower (its crown of merlons is ours, the drawing ends below it), `mir_things/` Torch, Key_Door, Barrier, Garlic, Purple_Jewel, Holy_Sign, Curtain, Rug, Shelf_32, Shelf_48, Shelf_80. Miro = Nigel's own model.
- Scratch `~/Project-Friday-Test/lktest/raeume_agenten/mir/arbeit`: `bau.sh ROOM ..` (NOREAD=1 = build only), `bild.sh NAME ROOM YAW PITCH DIST [START] [FLAGS]`, `rf.sh NAME ROOM START FLAGS JOBS` (robot, short print), `lauf.sh` (job files), `karte.py ROOM ..` (cell map as text), `paare.py` (contact sheet), `klassik.sh` (the original), `verhalten.txt` (all programs).
- robot: his START is a corner of a cell (+0.5); a gap of cells that are not in the map (void) is a wall at every height.

## Way to the tower broken on the cliff of 465 (user 2026-12-29), repaired
- Cells x 16..19, y 18..30 of 465: the drawn ground lay up to 55 units above and 50 below the way, he could not pass on foot (robot: 'no way'). Cause: the ramp over the one-cell steps (6 -> 7 -> 8) was smoothed together with the high wall on one side and the drop on the other, the fault of 468 (2026-12-26).
- Cure: `remake/rooms/land_mir.json` with `"stairs": [464, 465, 475]` (ramp from the heights of the way alone), then `land.sh 464,465,475` (auto does not see land files). Robot without a window: 464 -> 465 -> 475 and back free. The orc of 465 comes back after a while and can bar the narrow way: that is no fault of the land.

## Facts
- `TriggerCutscene(n)` / `WaitForCondition(n)` are decimal here, CSA_xxxx / TA_xx of the disassembly hexadecimal (139 = CSA_008B, 60 = TA_3C).
- Miro (entity type 0) looks exactly like Nigel (graphics of the player), picture of the running game, room 762.
- 758: Miro strikes Nigel (one heart) and he is thrown back down the stairs into 751; only the garlic (chest 750, used at y <= 5) drives him away.
- Climb destinations (table $00A35A): 755 -> 751, 759 -> 764 (the lifts); fall destinations: 750 -> 756, 751 -> 755, 752 / 753 -> 750, 764 -> 759, 783 -> 781.
- Music of the tower: $02 SND_MusicDungeon (RoomMusicLUT entry 4), recorded as music/2.wav (its round is not exact: equality .82).
- To watch Miro's fight in the original: room 782 needs the four skeletons gone and Nigel in the upper corner (cells x <= 11, y <= 13); LANDSTALKER_POKE = X words of slots 1 to 4 to 7F7F, hostile bit of slot 9 off (its text is cut at 255 letters!).
- Mir runs with speed 4 (Nigel 2), straight, stuck in corners; ball speed 4, attack $0300, only along the four directions (2026-12-26).
- Mir's AI ($1ABF36): nearer than 96 he draws back, farther than 112 he comes, between the two he casts (30 passes, ball at pass 15); beaten when 28 of 128 health are gone (TA_44), Miro when 25 of 125 are gone (TA_43).
- 775: shop table $0307, items 35 Record Book, 0 EkeEke, 18 Detox Grass. 754: four of the eight chests are empty (63 NONE), four are monsters.
- Jump: 28 high (JumpAcceleration $00400C): a block of 32 must not be climbed from the floor (`_too_high`).
- 752 / 753: the pit falls through 750 into 756 on to the platform with the mummies: the only way to the switch of flag 3.1.
- 777: the stair to 778 begins two steps high: the crate that falls when the mummies are down is the missing step.
- 761: the chest stands sunk in a pit and leaves him two units; here it may also be opened from the edge (user OK 2026-12-24).
- 763: the door from 761 opens on to a ledge one cell deep: he comes in with fewer steps (mir.gd `_read_room`).
- Shop price = item table $029304 x modifier / 16 (GetItemShopSellPrice); 775 has $10.
- Ways down in the floor (773 778 782 784) are shut by yellow platforms until the enemies are down: `_exits` in mir.gd counts them only when he stands down in the hole (before, one could walk out of Mir's fight over the lid).
- Build rooms one at a time or look at them: two builds side by side once left the floor of 750 white (picture file written by both).
