# MIR TOWER (area "mir", rooms 750..784): state, facts, open points

## STATE / NEXT STEP (2026-12-24, cut off by the usage limit)
**Proven by robot** (`arbeit/tueren.py`: put before the way out, all story flags set): every way out of 750 .. 769 and 771 .. 775 leads to the right room, apart from those that are shut on purpose: 767 -> 776 (covered by a thin platform), the three plates of 770 (until its switch is pressed), 771 -> 774 (gate, switch). Lists: `arbeit/tueren_1.log`. Not run: 776 .. 784.
Riddle of 750: the leap from the platform on to the block works, the rest stops at the bug below.
**Built, only looked at in pictures (or not at all):** floor / walls / things of all 35 rooms (contact sheets of 750 .. 766, 774 .. 776, 779, 781, 783, 784; NOT looked at: 767 .. 773, 777, 778, 780, 782).
**Written in `godot/areas/mir.gd`, NOT tested:** lifts 751 <-> 755 and 764 <-> 759, ladders (training.gd now extends climb.gd), Mir's questions at the signs, false walls, garlic + Miro's blow (758), Miro in 762 778 779 783, key door 779, disguised chests (seen waking), mushrooms by switch (766), priest's goods and Record Book (775; prices 40 / 20 are GUESSED, look them up; loading a record into 775: village.gd), Miro's fight 782, Mir's fight 784 (his first words were seen), jewel and way out 781 -> 475.
**BUG found, not mended, SHARED file:** in `dungeon.gd` `_update_npcs` calls `_update_things()` and then `super()` -> `route.gd` `_update_acts()` -> `_update_things()` AGAIN: every program (switch times, balls, platforms) runs TWICE per pass: the 240 of a switch are over after about 160 passes instead of 320 (750, `say` prints the pass now). It is so since the shrines were built (0aa6b4c9); mending it changes the finished shrines, so the lead has to decide. For this area alone: override `_update_acts` in mir.gd with an empty body.
**Exact next step:** 1. `func _update_acts() -> void: pass` in mir.gd, 750 once more (jobs below). 2. `python3 arbeit/tueren.py 776 .. 784`. 3. riddles room by room in the order of the way (750 garlic, 754, 755, 756 bridge flag 3.1, 757, 758 garlic, 759, 763, 764 .. 777 plates, 774 key, 779 door, 782, 784, 781). 4. contact sheet `AKTUELL_mir.png`. 5. run from the entrance to Mir. 6. outdoors 475, 464, 465.
- Robot jobs for 750 (start 12,14): `go:12,16.5;go:11.5,22.3;go:7.5,23;go:6,23.6;go:6,24.5;leap:6,29,25.35;go:6,30.7;go:6,33.5;go:12,33.5;go:18.4,33.5;go:18.4,26;go:18.2,23.6;push:N,10;act;wait:80;act;wait:120;say`
- Changes in shared files: acts.gd (PEOPLE is a var, `_command` hook), training.gd (extends climb.gd), climb.gd (constant renamed OVER_STEP), dungeon.gd (`key_door`, style mir in the wall places), robot.gd (`say` prints the pass), hud.gd + hud_icons.py (Garlic), village.gd + slots.gd (a record made in a dungeon).
- New models waiting for the user's OK: `mir_things/` Torch, Key_Door, Barrier, Garlic, Purple_Jewel, Holy_Sign, Curtain, Rug, Shelf_32, Shelf_48. Miro = Nigel's own model.
- Scratch: `~/Project-Friday-Test/lktest/raeume_agenten/mir/arbeit`: `bau.sh ROOM ..` (read + build), `bild.sh NAME ROOM YAW PITCH DIST [START] [FLAGS]` (invisible picture), `klassik.sh NAME ROOM X.sub,Y.sub,Z [FRAMES] [POKE]` (the original game), `k_<room>.png` (cell map over the drawing), `verhalten.txt` (all programs).

## Facts
- `TriggerCutscene(n)` / `WaitForCondition(n)` are decimal here, CSA_xxxx / TA_xx of the disassembly hexadecimal (139 = CSA_008B, 60 = TA_3C).
- Miro (entity type 0) looks exactly like Nigel (graphics of the player), picture of the running game, room 762.
- 758: Miro strikes Nigel (one heart) and he is thrown back down the stairs into 751; only the garlic (chest 750, used at y <= 5) drives him away.
- Climb destinations (table $00A35A): 755 -> 751, 759 -> 764 (the lifts); fall destinations: 750 -> 756, 751 -> 755, 752 / 753 -> 750, 764 -> 759, 783 -> 781.
- Music of the tower: $02 SND_MusicDungeon (RoomMusicLUT entry 4), recorded as music/2.wav (its round is not exact: equality .82).
- Mir's AI ($1ABF38): nearer than 96 he draws back, farther than 112 he comes, between the two he casts (30 passes, ball at pass 15); beaten when 28 of 128 health are gone (TA_44), Miro when 25 of 125 are gone (TA_43).
- 775: shop table $0307, items 35 Record Book, 0 EkeEke, 18 Detox Grass. 754: four of the eight chests are empty (63 NONE), four are monsters.
- Jump: 28 high (JumpAcceleration $00400C): a block of 32 must not be climbed from the floor (`_too_high`).
